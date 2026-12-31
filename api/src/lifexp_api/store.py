"""Saves the game. This is the only file that knows about the database.

For now it's SQLite, a whole database in one file. Moving to an online Postgres
database means changing this file and nothing else.
"""

import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import date, datetime, timezone
from pathlib import Path

from rules.ledger import Entry, Ledger
from rules.quests import Quest

TABLES = """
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
"""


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

    def quests(self) -> list[Quest]:
        """Every quest by date, then by time, with untimed quests last."""
        rows = self._connection.execute("SELECT * FROM quests ORDER BY date, start_time IS NULL, start_time, name")
        return [_as_quest(row) for row in rows]

    def quest(self, quest_id: str) -> Quest | None:
        row = self._connection.execute("SELECT * FROM quests WHERE id = ?", (quest_id,)).fetchone()
        return _as_quest(row) if row else None

    def save_quest(self, quest: Quest) -> None:
        """Add the quest, or update its date if it's already saved."""
        self._connection.execute(
            "INSERT INTO quests (id, name, rating, date, time_zone, start_time) VALUES (?, ?, ?, ?, ?, ?) "
            "ON CONFLICT (id) DO UPDATE SET date = excluded.date",
            (quest.id, quest.name, quest.rating, quest.date.isoformat(), quest.time_zone, quest.start_time),
        )


class Store:
    def __init__(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self._path = path
        with self._connect() as connection:
            connection.executescript(TABLES)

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
    return Quest(**{**dict(row), "date": date.fromisoformat(row["date"])})
