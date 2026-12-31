"""The Payday! item: earned by going to work, and doubles XP for a full day."""

from datetime import datetime, timedelta, timezone

from rules.ledger import Entry, Ledger

WORK_DAYS_NEEDED = 10
LASTS = timedelta(hours=24)
_KEY = "payday:"


def earned(work_days: int) -> int:
    """One for every 10 days worked."""
    return work_days // WORK_DAYS_NEEDED


def ready(ledger: Ledger, work_days: int) -> int:
    """How many the player has left to use."""
    return max(0, earned(work_days) - len(_uses(ledger)))


def active_until(ledger: Ledger, now: datetime) -> datetime | None:
    """When the double XP ends, or None if it isn't on."""
    ends = max((start + LASTS for start in _uses(ledger)), default=None)
    return ends if ends and now < ends else None


def record_use(ledger: Ledger, now: datetime) -> None:
    ledger.add(Entry(f"{_KEY}{now.astimezone(timezone.utc).isoformat()}", 0, 0, "Payday! used: double XP for 24 hours"))


def _uses(ledger: Ledger) -> list[datetime]:
    return [datetime.fromisoformat(entry.key.removeprefix(_KEY)) for entry in ledger.entries if entry.key.startswith(_KEY)]
