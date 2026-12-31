"""Quests that repeat, and the streak each one builds."""

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date, timedelta

from rules.quests import NotAllowed, Quest, Result

DAYS = ("mon", "tue", "wed", "thu", "fri", "sat", "sun")

# Quests are created this many days ahead, so one can be moved or cancelled early.
# It also limits the cost of being away: later days never become quests to miss.
DAYS_AHEAD = 6


@dataclass(frozen=True)
class Plan:
    """A quest that repeats, such as a class every Monday and Wednesday."""

    id: str
    name: str
    rating: int
    days: tuple[str, ...]
    first_date: date
    time_zone: str
    start_time: str | None = None
    last_date: date | None = None


def new_plan(plan: Plan) -> Plan:
    """Check a plan the player wants to add, and put its days in order."""
    days = tuple(day for day in DAYS if day in plan.days)
    if not days:
        raise NotAllowed("Pick at least one day to repeat on.")
    return Plan(**{**vars(plan), "days": days})


def upcoming_quests(plan: Plan, today: date) -> list[Quest]:
    """This plan's quests for the coming week, or its next one if that's later.

    The id is made from the plan and the date, so creating them twice is harmless.
    """
    start = max(today, plan.first_date)
    end = max(today + timedelta(days=DAYS_AHEAD), _next_day(plan, start))
    if plan.last_date is not None:
        end = min(end, plan.last_date)
    return [
        Quest(f"{plan.id}:{day}", plan.name, plan.rating, day, plan.time_zone, plan.start_time, plan.id)
        for day in _each_day(start, end)
        if DAYS[day.weekday()] in plan.days
    ]


def streak(results: Iterable[str | None]) -> int:
    """How many times in a row a repeating quest was finished, up to the latest.

    Give the results oldest first. A miss starts the count again. Cancelled and
    open quests neither add to a streak nor break it.
    """
    count = 0
    for result in results:
        if result == Result.DONE:
            count += 1
        elif result == Result.MISSED:
            count = 0
    return count


def _next_day(plan: Plan, start: date) -> date:
    return next(day for day in _each_day(start, start + timedelta(days=6)) if DAYS[day.weekday()] in plan.days)


def _each_day(start: date, end: date) -> list[date]:
    return [start + timedelta(days=number) for number in range((end - start).days + 1)]
