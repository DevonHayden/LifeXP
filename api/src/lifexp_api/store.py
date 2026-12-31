"""Saves the game. This is the only file that knows about the database.

For now it's SQLite, a whole database in one file. Moving to an online Postgres
database means changing this file and nothing else.
"""

import json
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import date, datetime, timezone
from pathlib import Path

from rules.ledger import Entry, Ledger
from rules.plans import Plan
from rules.quests import Quest

# Each step runs once on a saved game, in order. Never edit an old step: games that
# already ran it won't run it again. Add a new one at the end.
STEPS = (
    """
CREATE TABLE IF NOT EXISTS player (
    id INTEGER PRIMARY KEY CHECK (id = 1),
    time_zone TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS quests (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    rating INTEGER NOT NULL,
    date TEXT NOT NULL,
    time_zone TEXT NOT NULL,
    start_time TEXT
);
CREATE TABLE IF NOT EXISTS ledger (
    position INTEGER PRIMARY KEY AUTOINCREMENT,
    key TEXT NOT NULL UNIQUE,
    xp INTEGER NOT NULL,
    coins INTEGER NOT NULL,
    reason TEXT NOT NULL,
    result TEXT,
    created_at TEXT NOT NULL
);
""",
    """
CREATE TABLE plans (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    rating INTEGER NOT NULL,
    days TEXT NOT NULL,
    first_date TEXT NOT NULL,
    time_zone TEXT NOT NULL,
    start_time TEXT,
    last_date TEXT
);
ALTER TABLE quests ADD COLUMN plan_id TEXT REFERENCES plans (id);
ALTER TABLE player ADD COLUMN character TEXT;
ALTER TABLE player ADD COLUMN top TEXT NOT NULL DEFAULT 'hoodie';
""",
    # Anyone with quests has already played, so they skip the introduction.
    """
ALTER TABLE player ADD COLUMN username TEXT;
ALTER TABLE player ADD COLUMN intro_done INTEGER NOT NULL DEFAULT 0;
UPDATE player SET intro_done = 1 WHERE EXISTS (SELECT 1 FROM quests);
""",
    "ALTER TABLE quests ADD COLUMN titles TEXT NOT NULL DEFAULT '[]';",
    "ALTER TABLE player ADD COLUMN background TEXT NOT NULL DEFAULT 'steel';",
)


class SavedLedger(Ledger):
    """The ledger, with each new entry also written to the database."""

    def __init__(self, connection: sqlite3.Connection) -> None:
        super().__init__()
        self._connection = connection
        rows = connection.execute("SELECT key, xp, coins, reason, result FROM ledger ORDER BY position")
        for row in rows:
            super().add(Entry(**dict(row)))

    def add(self, entry: Entry) -> Entry:
        if self.get(entry.key) is None:
            self._connection.execute(
                "INSERT INTO ledger (key, xp, coins, reason, result, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (entry.key, entry.xp, entry.coins, entry.reason, entry.result,
                 datetime.now(timezone.utc).isoformat()),
            )
        return super().add(entry)


class Game:
    """Everything saved for the player, open for one request."""

    def __init__(self, connection: sqlite3.Connection) -> None:
        self._connection = connection
        self.ledger = SavedLedger(connection)

    @property
    def time_zone(self) -> str:
        row = self._connection.execute("SELECT time_zone FROM player").fetchone()
        return row["time_zone"] if row else "UTC"

    @time_zone.setter
    def time_zone(self, name: str) -> None:
        self._connection.execute(
            "INSERT INTO player (id, time_zone) VALUES (1, ?) "
            "ON CONFLICT (id) DO UPDATE SET time_zone = excluded.time_zone",
            (name,),
        )

    @property
    def look(self) -> dict[str, str]:
        """What the player uses for each kind of shop item."""
        row = self._connection.execute("SELECT character, top, background FROM player").fetchone()
        if row is None:
            return {"character": "man", "top": "hoodie", "background": "steel"}
        return {**dict(row), "character": row["character"] or "man"}

    def use_item(self, kind: str, item_id: str) -> None:
        column = {"character": "character", "top": "top", "background": "background"}[kind]
        self._connection.execute(f"UPDATE player SET {column} = ?", (item_id,))

    @property
    def introduction(self) -> dict[str, str | bool | None]:
        """The username, and whether the player has finished the introduction."""
        row = self._connection.execute("SELECT username, intro_done FROM player").fetchone()
        return {"username": row and row["username"], "intro_done": bool(row and row["intro_done"])}

    def save_username(self, username: str) -> None:
        self._connection.execute("UPDATE player SET username = ?", (username,))

    def finish_introduction(self) -> None:
        self._connection.execute("UPDATE player SET intro_done = 1")

    def plans(self) -> list[Plan]:
        return [_as_plan(row) for row in self._connection.execute("SELECT * FROM plans")]

    def save_plan(self, plan: Plan) -> None:
        """Add the plan, or update its last date if it's already saved."""
        self._connection.execute(
            "INSERT INTO plans (id, name, rating, days, first_date, time_zone, start_time, last_date) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?) ON CONFLICT (id) DO UPDATE SET last_date = excluded.last_date",
            (plan.id, plan.name, plan.rating, ",".join(plan.days), plan.first_date.isoformat(),
             plan.time_zone, plan.start_time, plan.last_date and plan.last_date.isoformat()),
        )

    def quests(self) -> list[Quest]:
        """Every quest by date, then by time, with untimed quests last."""
        rows = self._connection.execute("SELECT * FROM quests ORDER BY date, start_time IS NULL, start_time, name")
        return [_as_quest(row) for row in rows]

    def quest(self, quest_id: str) -> Quest | None:
        row = self._connection.execute("SELECT * FROM quests WHERE id = ?", (quest_id,)).fetchone()
        return _as_quest(row) if row else None

    def add_quest(self, quest: Quest) -> None:
        """Save a new quest. One that's already saved stays as it is."""
        self._connection.execute(
            "INSERT INTO quests (id, name, rating, date, time_zone, start_time, plan_id, titles) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?) ON CONFLICT (id) DO NOTHING",
            (quest.id, quest.name, quest.rating, quest.date.isoformat(), quest.time_zone,
             quest.start_time, quest.plan_id, json.dumps(quest.titles)),
        )

    def save_date(self, quest: Quest) -> None:
        self._connection.execute("UPDATE quests SET date = ? WHERE id = ?", (quest.date.isoformat(), quest.id))

    def save_titles(self, quest: Quest) -> None:
        self._connection.execute("UPDATE quests SET titles = ? WHERE id = ?", (json.dumps(quest.titles), quest.id))

    def delete_quest(self, quest: Quest) -> None:
        self._connection.execute("DELETE FROM quests WHERE id = ?", (quest.id,))


class Store:
    def __init__(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self._path = path
        with self._connect() as connection:
            done = connection.execute("PRAGMA user_version").fetchone()[0]
            for number, step in enumerate(STEPS[done:], start=done + 1):
                connection.executescript(f"BEGIN; {step} PRAGMA user_version = {number}; COMMIT;")

    @contextmanager
    def open_game(self) -> Iterator[Game]:
        """Let one request at a time change the game, and save all of it or none.

        One at a time matters because the size of an XP loss depends on the total.
        """
        with self._connect() as connection:
            connection.execute("BEGIN IMMEDIATE")
            try:
                yield Game(connection)
            except BaseException:
                connection.execute("ROLLBACK")
                raise
            connection.execute("COMMIT")

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        connection = sqlite3.connect(self._path, timeout=10, isolation_level=None)
        connection.row_factory = sqlite3.Row
        try:
            yield connection
        finally:
            connection.close()


def _as_quest(row: sqlite3.Row) -> Quest:
    return Quest(**{**dict(row), "date": date.fromisoformat(row["date"]), "titles": tuple(json.loads(row["titles"]))})


def _as_plan(row: sqlite3.Row) -> Plan:
    return Plan(**{
        **dict(row),
        "days": tuple(row["days"].split(",")),
        "first_date": date.fromisoformat(row["first_date"]),
        "last_date": row["last_date"] and date.fromisoformat(row["last_date"]),
    })
