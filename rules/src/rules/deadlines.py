"""When a quest counts as missed, in the player's own time zone."""

from datetime import date, datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo

from rules.balance import GRACE_DAYS


def deadline_for(quest_date: date, player_time_zone: str) -> datetime:
    """The first moment, in UTC, when the quest can no longer be marked."""
    day_after_grace = quest_date + timedelta(days=GRACE_DAYS + 1)
    local_midnight = datetime.combine(day_after_grace, time.min, ZoneInfo(player_time_zone))
    return local_midnight.astimezone(timezone.utc)


def is_past_deadline(quest_date: date, player_time_zone: str, now: datetime) -> bool:
    if now.tzinfo is None:
        raise ValueError("now must include a time zone")
    return now >= deadline_for(quest_date, player_time_zone)
