"""The addresses the screens can call, and what each one does.

Each call opens the saved game, asks the rules what should happen, and answers
with everything the screen needs to show.
"""

from collections.abc import Callable
from dataclasses import asdict, replace
from datetime import date, datetime, timedelta, timezone
from enum import StrEnum
from pathlib import Path
from typing import Annotated, Literal
from uuid import uuid4
from zoneinfo import ZoneInfo

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import AfterValidator, BaseModel, Field

from lifexp_api.store import Game, Store
from rules import badges as badge_rules
from rules import payday
from rules import plans as plan_rules
from rules import quests as quest_rules
from rules import shop as shop_rules
from rules.activities import DEFAULT_ACTIVITIES
from rules.balance import REWARDS, as_rank
from rules.ledger import Entry
from rules.levels import level_for, xp_to_reach, xp_until_next_level
from rules.plans import Plan
from rules.player import clean_username
from rules.quests import NotAllowed, Quest, Result
from rules.shop import ITEMS, Item
from rules.starter_logs import STARTER_LOGS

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
    repeat_days: list[Literal[plan_rules.DAYS]] = []
    titles: int = Field(default=0, ge=0, le=10)


class NewQuests(BaseModel):
    quests: list[NewQuest] = Field(min_length=1, max_length=20)


class PlayerResult(StrEnum):
    """Only the server can mark a quest as missed."""

    DONE = Result.DONE
    CANCELLED = Result.CANCELLED


class SetResult(BaseModel):
    result: PlayerResult


class SetUsername(BaseModel):
    username: str


class SetTitles(BaseModel):
    titles: list[str]


class MoveQuest(BaseModel):
    date: date


def create_app(store: Store, clock: Callable[[], datetime]) -> FastAPI:
    app = FastAPI(title="LifeXP")

    @app.exception_handler(NotAllowed)
    def explain(request: Request, problem: NotAllowed) -> JSONResponse:
        return JSONResponse({"detail": str(problem)}, status_code=409)

    @app.get("/api/choices")
    def choices() -> dict:
        """The default activities and quest logs, and what each rating is worth."""
        return {
            "activities": [asdict(activity) for activity in DEFAULT_ACTIVITIES],
            "starter_logs": [asdict(log) for log in STARTER_LOGS],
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
            create_repeating_quests(game, now)
            missed = quest_rules.settle_overdue(game.ledger, game.quests(), now)
            return describe(game, now, missed)

    @app.post("/api/username")
    def set_username(body: SetUsername) -> dict:
        with store.open_game() as game:
            game.save_username(clean_username(body.username))
            return describe(game, clock())

    @app.post("/api/introduction/finish")
    def finish_introduction() -> dict:
        with store.open_game() as game:
            game.finish_introduction()
            return describe(game, clock())

    @app.post("/api/quests")
    def add_quest(body: NewQuest) -> dict:
        now = clock()
        with store.open_game() as game:
            save_new_quest(game, body, now)
            create_repeating_quests(game, now)
            return describe(game, now)

    @app.post("/api/quests/many")
    def add_quests(body: NewQuests) -> dict:
        """Add a whole quest log. If one quest is refused, none are added."""
        now = clock()
        with store.open_game() as game:
            for quest in body.quests:
                save_new_quest(game, quest, now)
            create_repeating_quests(game, now)
            return describe(game, now)

    @app.post("/api/quests/{quest_id}/titles")
    def set_titles(quest_id: str, body: SetTitles) -> dict:
        with store.open_game() as game:
            game.save_titles(quest_rules.name_titles(find(game, quest_id), body.titles))
            return describe(game, clock())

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
            game.save_date(quest_rules.move(game.ledger, find(game, quest_id), body.date, now))
            return describe(game, now)

    @app.post("/api/plans/{plan_id}/stop")
    def stop_repeating(plan_id: str) -> dict:
        """Keep today's quest and the history, and drop the open quests after today."""
        now = clock()
        with store.open_game() as game:
            plan = next((plan for plan in game.plans() if plan.id == plan_id), None)
            if plan is None:
                raise HTTPException(404, "That repeating quest doesn't exist.")
            today = quest_rules.today_in(game.time_zone, now)
            game.save_plan(replace(plan, last_date=today))
            for quest in game.quests():
                if quest.plan_id == plan.id and quest.date > today and not quest_rules.outcome(game.ledger, quest):
                    game.delete_quest(quest)
            return describe(game, now)

    @app.post("/api/shop/{item_id}/buy")
    def buy(item_id: str) -> dict:
        """Buy an item and start using it."""
        with store.open_game() as game:
            item = find_item(item_id)
            shop_rules.buy(game.ledger, item)
            game.use_item(item.kind, item.id)
            return describe(game, clock())

    @app.post("/api/shop/{item_id}/use")
    def use(item_id: str) -> dict:
        with store.open_game() as game:
            item = find_item(item_id)
            shop_rules.check_can_use(game.ledger, item)
            game.use_item(item.kind, item.id)
            return describe(game, clock())

    @app.post("/api/items/payday/use")
    def use_payday() -> dict:
        now = clock()
        with store.open_game() as game:
            badge_rules.use_payday(game.ledger, badge_progress(game)["work"], now)
            return describe(game, now)

    return app


def results_by_plan(game: Game) -> dict[str, list[str | None]]:
    """Each repeating quest's results, oldest first."""
    results = {plan.id: [] for plan in game.plans()}
    # Ids end in the planned date, so moving a quest doesn't change its place.
    for quest in sorted(game.quests(), key=lambda quest: quest.id):
        if quest.plan_id in results:
            entry = quest_rules.outcome(game.ledger, quest)
            results[quest.plan_id].append(entry and entry.result)
    return results


def badge_progress(game: Game) -> dict[str, int]:
    done = [
        quest for quest in game.quests()
        if (entry := quest_rules.outcome(game.ledger, quest)) and entry.result == Result.DONE
    ]
    best = max(map(badge_rules.best_streak, results_by_plan(game).values()), default=0)
    return badge_rules.progress(game.ledger, done, best)


def save_new_quest(game: Game, body: NewQuest, now: datetime) -> None:
    quest = quest_rules.new_quest(Quest(
        uuid4().hex, body.name, body.rating, body.date, game.time_zone, body.start_time,
        titles=("",) * body.titles,
    ), now)
    if not body.repeat_days:
        game.add_quest(quest)
        return
    if body.titles:
        raise NotAllowed("Only a one-time quest can have titles to fill in.")
    game.save_plan(plan_rules.new_plan(Plan(
        quest.id, quest.name, quest.rating, tuple(body.repeat_days), quest.date,
        quest.time_zone, quest.start_time,
    )))


def create_repeating_quests(game: Game, now: datetime) -> None:
    today = quest_rules.today_in(game.time_zone, now)
    for plan in game.plans():
        for quest in plan_rules.upcoming_quests(plan, today):
            game.add_quest(quest)


def find_item(item_id: str) -> Item:
    if item_id not in ITEMS:
        raise HTTPException(404, "That item isn't in the shop.")
    return ITEMS[item_id]


def find(game: Game, quest_id: str) -> Quest:
    quest = game.quest(quest_id)
    if quest is None:
        raise HTTPException(404, "That quest doesn't exist.")
    return quest


def describe(game: Game, now: datetime, missed: list[Entry] = ()) -> dict:
    """What the screens show: every open quest, recent results, XP and history."""
    today = quest_rules.today_in(game.time_zone, now)
    results = {quest: quest_rules.outcome(game.ledger, quest) for quest in game.quests()}
    plans = {plan.id: plan for plan in game.plans()}
    streaks = {plan_id: plan_rules.streak(past) for plan_id, past in results_by_plan(game).items()}
    double_until = payday.active_until(game.ledger, now)
    quests = []
    for quest, entry in results.items():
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
            "xp_gained": REWARDS[quest.rating].xp_gained * (2 if double_until else 1),
            "result": entry.result if entry else None,
            "plan_id": quest.plan_id,
            "titles": quest.titles,
            "days": plans[quest.plan_id].days if quest.plan_id else [],
            "streak": streaks.get(quest.plan_id),
            "can_undo": quest_rules.can_undo(game.ledger, quest, now),
        })

    xp = game.ledger.total_xp
    level = level_for(xp)
    look = game.look
    progress = badge_progress(game)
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
            "best_streak": max(streaks.values(), default=0),
            **look,
            **game.introduction,
        },
        "shop": [
            {**asdict(item), "owned": shop_rules.owns(game.ledger, item), "in_use": look[item.kind] == item.id}
            for item in ITEMS.values()
        ],
        "badges": [
            {**asdict(badge), "progress": min(progress[badge.counts], badge.goal), "earned": progress[badge.counts] >= badge.goal}
            for badge in badge_rules.BADGES
        ],
        "payday": {
            "ready": payday.ready(game.ledger, progress["work"]),
            "active_until": double_until,
            "days_to_next": payday.WORK_DAYS_NEEDED - progress["work"] % payday.WORK_DAYS_NEEDED,
        },
    }


def start() -> FastAPI:
    """What `python tools/dev.py start` runs."""
    return create_app(Store(DATABASE_FILE), lambda: datetime.now(timezone.utc))
