"""What happens when a quest is finished, missed or excused."""

from dataclasses import dataclass
from datetime import date, datetime
from enum import StrEnum

from rules.balance import reward_for
from rules.deadlines import is_past_deadline
from rules.ledger import Entry, Ledger
from rules.levels import level_for, xp_to_reach


class Result(StrEnum):
    DONE = "done"
    MISSED = "missed"
    EXCUSED = "excused"


class WrongTime(Exception):
    """The result isn't allowed yet, or isn't allowed any more."""


@dataclass(frozen=True)
class Quest:
    """One day's quest, not the repeating plan it came from."""

    id: str
    name: str
    rating: int
    date: date
    time_zone: str


def settle(ledger: Ledger, quest: Quest, result: Result, now: datetime) -> Entry:
    """Record a quest's result once. Repeats return the result already saved."""
    key = f"quest:{quest.id}"
    saved = ledger.get(key)
    if saved is not None:
        return saved

    past_deadline = is_past_deadline(quest.date, quest.time_zone, now)
    if result is Result.MISSED and not past_deadline:
        raise WrongTime("the player can still mark this quest")
    if result is not Result.MISSED and past_deadline:
        raise WrongTime("the time to mark this quest has passed")

    reward = reward_for(quest.rating)
    if result is Result.DONE:
        xp, coins = reward.xp_gained, reward.coins
    elif result is Result.MISSED:
        xp, coins = -_xp_loss(ledger.total_xp, reward.xp_lost), 0
    else:
        xp, coins = 0, 0

    return ledger.add(Entry(key=key, xp=xp, coins=coins, reason=f"{quest.name}: {result}"))


def _xp_loss(total_xp: int, full_loss: int) -> int:
    """Losing XP never takes away a level the player already earned."""
    above_level_start = total_xp - xp_to_reach(level_for(total_xp))
    return min(full_loss, above_level_start)
