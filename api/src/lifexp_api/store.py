"""Saves the game. This is the only file that knows about the database.

While building, it's SQLite: a whole database in one file. Online, it's Postgres.
Both run the same steps and the same SQL, and `_Postgres` covers the differences.
"""

import hashlib
import json
import secrets
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from rules.ledger import Entry, Ledger
from rules.plans import Plan
from rules.quests import NotAllowed, Quest

SESSION_LENGTH = timedelta(days=180)
MAX_PLAYERS = 100  # keeps strangers from filling the free database
MAX_WRONG_PASSWORDS = 10
WRONG_PASSWORD_WINDOW = timedelta(minutes=15)
PASSWORD_COST = 2**14  # how much work one guess takes. Changing it breaks saved passwords.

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
    # Many players instead of one. A game saved before this belongs to the player
    # 'first', and the first account created on that computer takes it over.
    """
CREATE TABLE players (
    id TEXT PRIMARY KEY,
    username TEXT,
    sign_in_name TEXT UNIQUE,
    password TEXT,
    time_zone TEXT NOT NULL DEFAULT 'UTC',
    character TEXT NOT NULL DEFAULT 'man',
    top TEXT NOT NULL DEFAULT 'hoodie',
    background TEXT NOT NULL DEFAULT 'steel',
    intro_done INTEGER NOT NULL DEFAULT 0
);
INSERT INTO players (id, username, time_zone, character, top, background, intro_done)
    SELECT 'first', username, time_zone, COALESCE(character, 'man'), top, background, intro_done FROM player;
DROP TABLE player;
CREATE TABLE sessions (
    token_hash TEXT PRIMARY KEY,
    player_id TEXT NOT NULL REFERENCES players (id),
    created_at TEXT NOT NULL
);
CREATE TABLE wrong_passwords (
    sign_in_name TEXT NOT NULL,
    created_at TEXT NOT NULL
);
ALTER TABLE plans ADD COLUMN player_id TEXT NOT NULL DEFAULT 'first';
ALTER TABLE quests ADD COLUMN player_id TEXT NOT NULL DEFAULT 'first';
CREATE INDEX plans_by_player ON plans (player_id);
CREATE INDEX quests_by_player ON quests (player_id);
ALTER TABLE ledger RENAME TO old_ledger;
CREATE TABLE ledger (
    position INTEGER PRIMARY KEY AUTOINCREMENT,
    player_id TEXT NOT NULL REFERENCES players (id),
    key TEXT NOT NULL,
    xp INTEGER NOT NULL,
    coins INTEGER NOT NULL,
    reason TEXT NOT NULL,
    result TEXT,
    created_at TEXT NOT NULL,
    UNIQUE (player_id, key)
);
INSERT INTO ledger (player_id, key, xp, coins, reason, result, created_at)
    SELECT 'first', key, xp, coins, reason, result, created_at FROM old_ledger ORDER BY position;
DROP TABLE old_ledger;
""",
)


class SignedOut(Exception):
    """The request didn't come from a signed-in player."""


class SavedLedger(Ledger):
    """The ledger, with each new entry also written to the database."""

    def __init__(self, connection: "Connection", player_id: str) -> None:
        super().__init__()
        self._connection = connection
        self._player_id = player_id
        rows = connection.execute(
            "SELECT key, xp, coins, reason, result FROM ledger WHERE player_id = ? ORDER BY position", (player_id,)
        )
        for row in rows:
            super().add(Entry(**dict(row)))

    def add(self, entry: Entry) -> Entry:
        if self.get(entry.key) is None:
            self._connection.execute(
                "INSERT INTO ledger (player_id, key, xp, coins, reason, result, created_at) "
                "VALUES (?, ?, ?, ?, ?, ?, ?)",
                (self._player_id, entry.key, entry.xp, entry.coins, entry.reason, entry.result,
                 datetime.now(timezone.utc).isoformat()),
            )
        return super().add(entry)


class Game:
    """Everything saved for one player, open for one request."""

    def __init__(self, connection: "Connection", player_id: str) -> None:
        self._connection = connection
        self._player_id = player_id
        self.ledger = SavedLedger(connection, player_id)

    def _player(self) -> dict:
        return dict(self._connection.execute("SELECT * FROM players WHERE id = ?", (self._player_id,)).fetchone())

    def _set(self, column: str, value: str | int) -> None:
        self._connection.execute(f"UPDATE players SET {column} = ? WHERE id = ?", (value, self._player_id))

    @property
    def time_zone(self) -> str:
        return self._player()["time_zone"]

    @time_zone.setter
    def time_zone(self, name: str) -> None:
        self._set("time_zone", name)

    @property
    def look(self) -> dict[str, str]:
        """What the player uses for each kind of shop item."""
        player = self._player()
        return {kind: player[kind] for kind in ("character", "top", "background")}

    def use_item(self, kind: str, item_id: str) -> None:
        self._set({"character": "character", "top": "top", "background": "background"}[kind], item_id)

    @property
    def introduction(self) -> dict[str, str | bool | None]:
        """The username, and whether the player has finished the introduction."""
        player = self._player()
        return {"username": player["username"], "intro_done": bool(player["intro_done"])}

    def save_username(self, username: str) -> None:
        _check_name_is_free(self._connection, username, self._player_id)
        self._set("username", username)
        self._set("sign_in_name", username.casefold())

    def finish_introduction(self) -> None:
        self._set("intro_done", 1)

    def plans(self) -> list[Plan]:
        return [_as_plan(row) for row in self._connection.execute(
            "SELECT * FROM plans WHERE player_id = ?", (self._player_id,)
        )]

    def save_plan(self, plan: Plan) -> None:
        """Add the plan, or update its last date if it's already saved."""
        self._connection.execute(
            "INSERT INTO plans (player_id, id, name, rating, days, first_date, time_zone, start_time, last_date) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?) ON CONFLICT (id) DO UPDATE SET last_date = excluded.last_date",
            (self._player_id, plan.id, plan.name, plan.rating, ",".join(plan.days), plan.first_date.isoformat(),
             plan.time_zone, plan.start_time, plan.last_date and plan.last_date.isoformat()),
        )

    def quests(self) -> list[Quest]:
        """Every quest by date, then by time, with untimed quests last."""
        rows = self._connection.execute(
            "SELECT * FROM quests WHERE player_id = ? ORDER BY date, start_time IS NULL, start_time, name",
            (self._player_id,),
        )
        return [_as_quest(row) for row in rows]

    def quest(self, quest_id: str) -> Quest | None:
        row = self._connection.execute(
            "SELECT * FROM quests WHERE id = ? AND player_id = ?", (quest_id, self._player_id)
        ).fetchone()
        return _as_quest(row) if row else None

    def add_quest(self, quest: Quest) -> None:
        """Save a new quest. One that's already saved stays as it is."""
        self._connection.execute(
            "INSERT INTO quests (player_id, id, name, rating, date, time_zone, start_time, plan_id, titles) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?) ON CONFLICT (id) DO NOTHING",
            (self._player_id, quest.id, quest.name, quest.rating, quest.date.isoformat(), quest.time_zone,
             quest.start_time, quest.plan_id, json.dumps(quest.titles)),
        )

    def save_date(self, quest: Quest) -> None:
        self._change_quest("UPDATE quests SET date = ?", quest, quest.date.isoformat())

    def save_titles(self, quest: Quest) -> None:
        self._change_quest("UPDATE quests SET titles = ?", quest, json.dumps(quest.titles))

    def delete_quest(self, quest: Quest) -> None:
        self._change_quest("DELETE FROM quests", quest)

    def _change_quest(self, change: str, quest: Quest, *values: str) -> None:
        self._connection.execute(f"{change} WHERE id = ? AND player_id = ?", (*values, quest.id, self._player_id))


class Store:
    """Opens the database: a file on this computer, or an online address."""

    def __init__(self, place: Path | str) -> None:
        self._connect = _Postgres(place) if isinstance(place, str) else _Sqlite(place)
        with self._connect() as connection:
            self._connect.run_steps(connection)

    @contextmanager
    def open_game(self, token: str | None, now: datetime) -> Iterator[Game]:
        """Let one request at a time change a player's game, and save all of it or none.

        One at a time matters because the size of an XP loss depends on the total.
        """
        with self._save_all_or_none() as connection:
            session = token and connection.execute(
                "SELECT player_id FROM sessions WHERE token_hash = ? AND created_at > ?",
                (_hash_token(token), (now - SESSION_LENGTH).isoformat()),
            ).fetchone()
            if not session:
                raise SignedOut
            self._connect.lock_player(connection, session["player_id"])
            yield Game(connection, session["player_id"])

    def create_player(self, username: str, password: str, now: datetime) -> str:
        """Save a new account and sign it in. Answers with the session's token."""
        hashed = _hash_password(password)
        with self._save_all_or_none() as connection:
            _check_name_is_free(connection, username)
            players = connection.execute("SELECT COUNT(*) AS total FROM players").fetchone()["total"]
            unclaimed = connection.execute("SELECT id FROM players WHERE password IS NULL").fetchone()
            if unclaimed:
                player_id = unclaimed["id"]
            elif players >= MAX_PLAYERS:
                raise NotAllowed("LifeXP is full right now. No new accounts can be created.")
            else:
                player_id = secrets.token_hex(16)
                connection.execute("INSERT INTO players (id) VALUES (?)", (player_id,))
            connection.execute(
                "UPDATE players SET username = ?, sign_in_name = ?, password = ? WHERE id = ?",
                (username, username.casefold(), hashed, player_id),
            )
            return _start_session(connection, player_id, now)

    def sign_in(self, username: str, password: str, now: datetime) -> str:
        """Check the password and answer with a new session's token."""
        name = " ".join(username.split()).casefold()
        with self._save_all_or_none() as connection:
            wrong = connection.execute(
                "SELECT COUNT(*) AS total FROM wrong_passwords WHERE sign_in_name = ? AND created_at > ?",
                (name, (now - WRONG_PASSWORD_WINDOW).isoformat()),
            ).fetchone()["total"]
            if wrong >= MAX_WRONG_PASSWORDS:
                raise NotAllowed("Too many wrong passwords. Try again in 15 minutes.")
            player = connection.execute("SELECT id, password FROM players WHERE sign_in_name = ?", (name,)).fetchone()
            if player and _password_matches(password, player["password"]):
                connection.execute("DELETE FROM wrong_passwords WHERE sign_in_name = ?", (name,))
                return _start_session(connection, player["id"], now)
            connection.execute(
                "DELETE FROM wrong_passwords WHERE created_at <= ?", ((now - WRONG_PASSWORD_WINDOW).isoformat(),)
            )
            connection.execute("INSERT INTO wrong_passwords VALUES (?, ?)", (name, now.isoformat()))
        raise NotAllowed("That username and password don't match.")

    def sign_out(self, token: str) -> None:
        with self._save_all_or_none() as connection:
            connection.execute("DELETE FROM sessions WHERE token_hash = ?", (_hash_token(token),))

    @contextmanager
    def _save_all_or_none(self) -> Iterator["Connection"]:
        with self._connect() as connection:
            connection.execute(self._connect.BEGIN)
            try:
                yield connection
            except BaseException:
                connection.execute("ROLLBACK")
                raise
            connection.execute("COMMIT")


class _Sqlite:
    """A database file on this computer."""

    BEGIN = "BEGIN IMMEDIATE"  # locks the whole file, so one request writes at a time

    def __init__(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self._path = path

    @contextmanager
    def __call__(self) -> Iterator[sqlite3.Connection]:
        connection = sqlite3.connect(self._path, timeout=10, isolation_level=None)
        connection.row_factory = sqlite3.Row
        try:
            yield connection
        finally:
            connection.close()

    def run_steps(self, connection: sqlite3.Connection) -> None:
        done = connection.execute("PRAGMA user_version").fetchone()[0]
        for number, step in enumerate(STEPS[done:], start=done + 1):
            connection.executescript(f"BEGIN; {step} PRAGMA user_version = {number}; COMMIT;")

    def lock_player(self, connection: sqlite3.Connection, player_id: str) -> None:
        pass  # BEGIN IMMEDIATE already did


class _Postgres:
    """An online database, reached by its address."""

    BEGIN = "BEGIN"

    def __init__(self, address: str) -> None:
        self._address = address

    @contextmanager
    def __call__(self) -> Iterator["_PostgresConnection"]:
        import psycopg  # only needed online

        # The online database shares its connections, so prepared statements stay off.
        with psycopg.connect(
            self._address, autocommit=True, prepare_threshold=None, row_factory=psycopg.rows.dict_row
        ) as connection:
            yield _PostgresConnection(connection)

    def run_steps(self, connection: "_PostgresConnection") -> None:
        connection.execute("BEGIN")
        # Two copies of the server can start together. The second waits here.
        connection.execute("SELECT pg_advisory_xact_lock(2027)")
        connection.execute("CREATE TABLE IF NOT EXISTS steps_done (number INTEGER PRIMARY KEY)")
        done = connection.execute("SELECT COUNT(*) AS total FROM steps_done").fetchone()["total"]
        for number, step in enumerate(STEPS[done:], start=done + 1):
            connection.execute(step.replace(
                "INTEGER PRIMARY KEY AUTOINCREMENT", "BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY"
            ))
            connection.execute("INSERT INTO steps_done VALUES (?)", (number,))
        connection.execute("COMMIT")

    def lock_player(self, connection: "_PostgresConnection", player_id: str) -> None:
        connection.execute("SELECT id FROM players WHERE id = ? FOR UPDATE", (player_id,))


class _PostgresConnection:
    """Lets Postgres run SQL written with SQLite's ? marks."""

    def __init__(self, connection) -> None:
        self._connection = connection

    def execute(self, sql: str, values: tuple = ()):
        return self._connection.execute(sql.replace("?", "%s"), values or None)


Connection = sqlite3.Connection | _PostgresConnection


def _check_name_is_free(connection: Connection, username: str, player_id: str = "") -> None:
    taken = connection.execute(
        "SELECT id FROM players WHERE sign_in_name = ? AND id <> ?", (username.casefold(), player_id)
    ).fetchone()
    if taken:
        raise NotAllowed("That username is taken.")


def _start_session(connection: Connection, player_id: str, now: datetime) -> str:
    """Only the token's hash is saved, so a leaked database can't sign anyone in."""
    token = secrets.token_urlsafe(32)
    connection.execute("DELETE FROM sessions WHERE created_at <= ?", ((now - SESSION_LENGTH).isoformat(),))
    connection.execute("INSERT INTO sessions VALUES (?, ?, ?)", (_hash_token(token), player_id, now.isoformat()))
    return token


def _hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def _hash_password(password: str, salt: bytes | None = None) -> str:
    """Scrambled one way. It's slow on purpose, which makes guessing expensive."""
    salt = salt or secrets.token_bytes(16)
    return f"{salt.hex()}:{hashlib.scrypt(password.encode(), salt=salt, n=PASSWORD_COST, r=8, p=5).hex()}"


def _password_matches(password: str, saved: str) -> bool:
    salt = bytes.fromhex(saved.split(":")[0])
    return secrets.compare_digest(_hash_password(password, salt), saved)


def _as_quest(row) -> Quest:
    return Quest(**{**_without_player(row), "date": date.fromisoformat(row["date"]), "titles": tuple(json.loads(row["titles"]))})


def _as_plan(row) -> Plan:
    return Plan(**{
        **_without_player(row),
        "days": tuple(row["days"].split(",")),
        "first_date": date.fromisoformat(row["first_date"]),
        "last_date": row["last_date"] and date.fromisoformat(row["last_date"]),
    })


def _without_player(row) -> dict:
    return {column: value for column, value in dict(row).items() if column != "player_id"}
