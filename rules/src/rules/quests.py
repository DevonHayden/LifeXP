"""What a player can do with a quest: add, finish, cancel, undo and move it."""

from collections.abc import Iterable
from dataclasses import dataclass, replace
from datetime import date, datetime
from enum import StrEnum
from zoneinfo import ZoneInfo

from rules.balance import reward_for
from rules.content import problem_with
from rules.deadlines import is_past_deadline
from rules.ledger import Entry, Ledger
from rules.levels import level_for, xp_to_reach
from rules.payday import active_until

MAX_NAME_LENGTH = 60
MAX_TITLE_LENGTH = 80


class Result(StrEnum):
    DONE = "done"
    MISSED = "missed"
    CANCELLED = "cancelled"


class NotAllowed(Exception):
    """The rules don't allow this. The message is written for the player."""


@dataclass(frozen=True)
class Quest:
    """One day's quest, not the repeating plan it came from."""

    id: str
    name: str
    rating: int
    date: date
    time_zone: str
    start_time: str | None = None
    plan_id: str | None = None  # set when it came from a repeating plan
    titles: tuple[str, ...] = ()  # blanks to fill in, such as three books to find


def today_in(time_zone: str, now: datetime) -> date:
    return now.astimezone(ZoneInfo(time_zone)).date()


def new_quest(quest: Quest, now: datetime) -> Quest:
    """Check a quest the player wants to add, and tidy its name."""
    name = " ".join(quest.name.split())
    if not name:
        raise NotAllowed("Give the quest a name.")
    if len(name) > MAX_NAME_LENGTH:
        raise NotAllowed(f"Keep the name to {MAX_NAME_LENGTH} characters or fewer.")
    _check_words(name)
    reward_for(quest.rating)  # raises an error if the rating isn't 1 to 5
    _check_not_in_the_past(quest.date, quest.time_zone, now)
    return replace(quest, name=name)


def outcome(ledger: Ledger, quest: Quest) -> Entry | None:
    """The quest's current result, or None if it's still open."""
    return ledger.get(_result_key(ledger, quest))


def settle(ledger: Ledger, quest: Quest, result: Result, now: datetime) -> Entry:
    """Record a quest's result once. Repeats return the result already saved."""
    saved = outcome(ledger, quest)
    if saved is not None:
        return saved

    past_deadline = is_past_deadline(quest.date, quest.time_zone, now)
    if result is Result.MISSED and not past_deadline:
        raise NotAllowed("There is still time to finish this quest.")
    if result is not Result.MISSED and past_deadline:
        raise NotAllowed("The time to mark this quest has passed.")

    reward = reward_for(quest.rating)
    if result is Result.DONE:
        xp, coins = reward.xp_gained * (2 if active_until(ledger, now) else 1), reward.coins
    elif result is Result.MISSED:
        xp, coins = -_xp_loss(ledger.total_xp, reward.xp_lost), 0
    else:
        xp, coins = 0, 0

    return ledger.add(Entry(_result_key(ledger, quest), xp, coins, f"{quest.name}: {result}", result))


def settle_overdue(ledger: Ledger, quests: Iterable[Quest], now: datetime) -> list[Entry]:
    """Mark every open quest past its deadline as missed, oldest first."""
    return [
        settle(ledger, quest, Result.MISSED, now)
        for quest in sorted(quests, key=lambda quest: quest.date)
        if outcome(ledger, quest) is None and is_past_deadline(quest.date, quest.time_zone, now)
    ]


def can_undo(ledger: Ledger, quest: Quest, now: datetime) -> bool:
    return outcome(ledger, quest) is not None and not is_past_deadline(quest.date, quest.time_zone, now)


def undo(ledger: Ledger, quest: Quest, now: datetime) -> None:
    """Reopen a quest by adding an entry that takes back what it earned.

    Undoing can lower a level, because the XP was never really earned.
    """
    saved = outcome(ledger, quest)
    if saved is None:
        return
    if not can_undo(ledger, quest, now):
        raise NotAllowed("The time to change this quest has passed.")
    # Otherwise undoing and finishing again would earn the same coins twice.
    if ledger.total_coins < saved.coins:
        raise NotAllowed("You already spent the coins from this quest.")
    # A quest missed in between may have used some of this XP, so stop at zero.
    xp = min(saved.xp, ledger.total_xp)
    ledger.add(Entry(_undo_key(saved.key), -xp, -saved.coins, f"{quest.name}: undone"))


def move(ledger: Ledger, quest: Quest, new_date: date, now: datetime) -> Quest:
    """Give an open quest a new date."""
    if outcome(ledger, quest) is not None:
        raise NotAllowed("This quest already has a result, so it can't be moved.")
    if is_past_deadline(quest.date, quest.time_zone, now):
        raise NotAllowed("The time to change this quest has passed.")
    _check_not_in_the_past(new_date, quest.time_zone, now)
    return replace(quest, date=new_date)


def name_titles(quest: Quest, titles: Iterable[str]) -> Quest:
    """Fill in the quest's titles. Any of them can stay blank."""
    tidy = tuple(" ".join(title.split()) for title in titles)
    if len(tidy) != len(quest.titles):
        raise NotAllowed(f"This quest has room for {len(quest.titles)} titles.")
    if any(len(title) > MAX_TITLE_LENGTH for title in tidy):
        raise NotAllowed(f"Keep each title to {MAX_TITLE_LENGTH} characters or fewer.")
    for title in tidy:
        _check_words(title)
    return replace(quest, titles=tidy)


def _result_key(ledger: Ledger, quest: Quest) -> str:
    """Each undo starts a new attempt, so the same quest can be finished again."""
    attempt = 1
    while ledger.get(_undo_key(f"quest:{quest.id}:{attempt}")):
        attempt += 1
    return f"quest:{quest.id}:{attempt}"


def _undo_key(result_key: str) -> str:
    return f"undo:{result_key}"


def _check_words(text: str) -> None:
    if problem := problem_with(text):
        raise NotAllowed(problem)


def _check_not_in_the_past(day: date, time_zone: str, now: datetime) -> None:
    if day < today_in(time_zone, now):
        raise NotAllowed("Pick today or a later date.")


def _xp_loss(total_xp: int, full_loss: int) -> int:
    """Losing XP never takes away a level the player already earned."""
    above_level_start = total_xp - xp_to_reach(level_for(total_xp))
    return min(full_loss, above_level_start)
