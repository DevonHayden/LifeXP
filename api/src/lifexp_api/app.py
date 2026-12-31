"""The addresses the screens can call, and what each one does.

Each call opens the saved game, asks the rules what should happen, and answers
with everything the screen needs to show.
"""

from collections.abc import Callable
from dataclasses import asdict
from datetime import date, datetime, timedelta, timezone
from enum import StrEnum
from pathlib import Path
from typing import Annotated
from uuid import uuid4
from zoneinfo import ZoneInfo

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import AfterValidator, BaseModel, Field

from lifexp_api.store import Game, Store
from rules import quests as quest_rules
from rules.activities import DEFAULT_ACTIVITIES
from rules.balance import REWARDS, as_rank
from rules.ledger import Entry
from rules.levels import level_for, xp_to_reach, xp_until_next_level
from rules.quests import NotAllowed, Quest, Result

DATABASE_FILE = Path(__file__).resolve().parents[3] / "data" / "lifexp.db"
HISTORY_LENGTH = 20


def _known_time_zone(name: str) -> str:
    try:
        ZoneInfo(name)
    except (KeyError, ValueError, OSError):
        raise ValueError("unknown time zone") from None
    return name


class OpenGame(BaseModel):
    time_zone: Annotated[str, AfterValidator(_known_time_zone)]


class NewQuest(BaseModel):
    name: str
    rating: int = Field(ge=min(REWARDS), le=max(REWARDS))
    date: date
    start_time: str | None = Field(default=None, pattern=r"^([01]\d|2[0-3]):[0-5]\d$")


class PlayerResult(StrEnum):
    """Only the server can mark a quest as missed."""

    DONE = Result.DONE
    CANCELLED = Result.CANCELLED


class SetResult(BaseModel):
    result: PlayerResult


class MoveQuest(BaseModel):
    date: date


def create_app(store: Store, clock: Callable[[], datetime]) -> FastAPI:
    app = FastAPI(title="LifeXP")

    @app.exception_handler(NotAllowed)
    def explain(request: Request, problem: NotAllowed) -> JSONResponse:
        return JSONResponse({"detail": str(problem)}, status_code=409)

    @app.get("/api/choices")
    def choices() -> dict:
        """The default activities, and what each rating is worth."""
        return {
            "activities": [asdict(activity) for activity in DEFAULT_ACTIVITIES],
            "ratings": [
                {"rating": rating, "rank": as_rank(rating), **asdict(reward)}
                for rating, reward in REWARDS.items()
            ],
        }

    @app.post("/api/open")
    def open_game(body: OpenGame) -> dict:
        """The player opened the app."""
        now = clock()
        with store.open_game() as game:
            game.time_zone = body.time_zone
            missed = quest_rules.settle_overdue(game.ledger, game.quests(), now)
            return describe(game, now, missed)

    @app.post("/api/quests")
    def add_quest(body: NewQuest) -> dict:
        now = clock()
        with store.open_game() as game:
            quest = Quest(uuid4().hex, body.name, body.rating, body.date, game.time_zone, body.start_time)
            game.save_quest(quest_rules.new_quest(quest, now))
            return describe(game, now)

    @app.post("/api/quests/{quest_id}/result")
    def set_result(quest_id: str, body: SetResult) -> dict:
        now = clock()
        with store.open_game() as game:
            quest_rules.settle(game.ledger, find(game, quest_id), Result(body.result), now)
            return describe(game, now)

    @app.post("/api/quests/{quest_id}/undo")
    def undo(quest_id: str) -> dict:
        now = clock()
        with store.open_game() as game:
            quest_rules.undo(game.ledger, find(game, quest_id), now)
            return describe(game, now)

    @app.post("/api/quests/{quest_id}/move")
    def move(quest_id: str, body: MoveQuest) -> dict:
        now = clock()
        with store.open_game() as game:
            game.save_quest(quest_rules.move(game.ledger, find(game, quest_id), body.date, now))
            return describe(game, now)

    return app


def find(game: Game, quest_id: str) -> Quest:
    quest = game.quest(quest_id)
    if quest is None:
        raise HTTPException(404, "That quest doesn't exist.")
    return quest


def describe(game: Game, now: datetime, missed: list[Entry] = ()) -> dict:
    """What the screens show: every open quest, recent results, XP and history."""
    today = quest_rules.today_in(game.time_zone, now)
    quests = []
    for quest in game.quests():
        entry = quest_rules.outcome(game.ledger, quest)
        if entry is not None and quest.date < today - timedelta(days=1):
            continue
        quests.append({
            "id": quest.id,
            "name": quest.name,
            "date": quest.date,
            "start_time": quest.start_time,
            "rating": quest.rating,
            "rank": as_rank(quest.rating),
            **asdict(REWARDS[quest.rating]),
            "result": entry.result if entry else None,
            "can_undo": quest_rules.can_undo(game.ledger, quest, now),
        })

    xp = game.ledger.total_xp
    level = level_for(xp)
    return {
        "date": today,
        "quests": quests,
        "history": [asdict(entry) for entry in reversed(game.ledger.entries[-HISTORY_LENGTH:])],
        "just_missed": [asdict(entry) for entry in missed],
        "player": {
            "xp": xp,
            "coins": game.ledger.total_coins,
            "level": level,
            "level_xp": xp - xp_to_reach(level),
            "level_size": xp_to_reach(level + 1) - xp_to_reach(level),
            "xp_to_next": xp_until_next_level(xp),
        },
    }


def start() -> FastAPI:
    """What `python tools/dev.py start` runs."""
    return create_app(Store(DATABASE_FILE), lambda: datetime.now(timezone.utc))
