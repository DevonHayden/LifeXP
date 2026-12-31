"""Badges, worked out from what the player has done. Nothing here is saved.

Working them out each time means undoing a quest also takes back its progress.
"""

import re
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime

from rules import payday
from rules.ledger import Ledger
from rules.levels import level_for
from rules.quests import NotAllowed, Quest, Result


@dataclass(frozen=True)
class Badge:
    id: str
    name: str
    about: str
    counts: str  # which number from `progress` it follows
    goal: int
    icon: str
    unlocks: str | None = None


BADGES = (
    Badge("payday", "Payday!", "Go to work on 10 days.", "work", payday.WORK_DAYS_NEEDED, "work", "Payday! item"),
    Badge("online", "Online", "Finish your first quest.", "done", 1, "check"),
    Badge("functional", "Functional", "Finish 10 quests.", "done", 10, "check"),
    Badge("relentless", "Relentless", "Finish 50 quests.", "done", 50, "check"),
    Badge("locked-in", "Locked In", "Finish a repeating quest 7 times in a row.", "streak", 7, "flame"),
    Badge("unbroken", "Unbroken", "Finish a repeating quest 30 times in a row.", "streak", 30, "flame"),
    Badge("rising", "Rising", "Reach level 5.", "level", 5, "star"),
    Badge("ascended", "Ascended", "Reach level 10.", "level", 10, "star"),
    Badge("scholar", "Scholar", "Go to class or study on 20 days.", "school", 20, "school"),
    Badge("book-worm", "Book Worm", "Read on 10 days.", "read", 10, "book"),
    Badge("athlete", "Athlete", "Go to the gym or work out on 10 days.", "gym", 10, "gym"),
    Badge("first-purchase", "First Purchase", "Buy something in the shop.", "bought", 1, "coin"),
)

# A quest counts toward these when its name has one of the words.
_NAMES = {
    "work": re.compile(r"\bshifts?\b|\bovertime\b|\b(?:go|going) to work\b|\bwork (?:a|at|from)\b", re.I),
    "school": re.compile(r"\bclass\b|\blecture\b|\bstudy(?:ing)?\b", re.I),
    "read": re.compile(r"\bread(?:ing)?\b", re.I),
    "gym": re.compile(r"\bgym\b|\bwork ?out\b", re.I),
}


def progress(ledger: Ledger, done: Iterable[Quest], best_streak: int) -> dict[str, int]:
    """The numbers badges follow. Ten work quests on one day are still one day."""
    done = list(done)
    days = {kind: len({quest.date for quest in done if name.search(quest.name)}) for kind, name in _NAMES.items()}
    return {
        **days,
        "done": len(done),
        "streak": best_streak,
        "level": level_for(ledger.total_xp),
        "bought": sum(entry.key.startswith("buy:") for entry in ledger.entries),
    }


def best_streak(results: Iterable[str | None]) -> int:
    """The longest run of finished quests, even if it has ended since."""
    best = count = 0
    for result in results:
        if result == Result.DONE:
            count += 1
            best = max(best, count)
        elif result == Result.MISSED:
            count = 0
    return best


def use_payday(ledger: Ledger, work_days: int, now: datetime) -> None:
    if payday.active_until(ledger, now):
        raise NotAllowed("Payday! is already on. Save the next one for later.")
    if not payday.ready(ledger, work_days):
        raise NotAllowed(f"Go to work on {payday.WORK_DAYS_NEEDED} days to earn a Payday!.")
    payday.record_use(ledger, now)
