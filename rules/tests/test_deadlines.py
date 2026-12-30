from datetime import date, datetime, timedelta, timezone

import pytest

from rules.deadlines import deadline_for, is_past_deadline

PHILLY = "America/New_York"


def test_a_quest_can_be_marked_until_the_end_of_the_next_day():
    deadline = deadline_for(date(2027, 1, 11), PHILLY)
    assert deadline == datetime(2027, 1, 13, 5, 0, tzinfo=timezone.utc)
    assert not is_past_deadline(date(2027, 1, 11), PHILLY, deadline - timedelta(seconds=1))
    assert is_past_deadline(date(2027, 1, 11), PHILLY, deadline)


def test_players_in_different_time_zones_have_different_deadlines():
    philly = deadline_for(date(2027, 1, 11), PHILLY)
    los_angeles = deadline_for(date(2027, 1, 11), "America/Los_Angeles")
    assert los_angeles - philly == timedelta(hours=3)


def test_the_deadline_stays_at_midnight_when_the_clocks_change():
    # Clocks go forward in Philadelphia on March 14, 2027.
    before = deadline_for(date(2027, 3, 12), PHILLY)
    after = deadline_for(date(2027, 3, 13), PHILLY)
    assert after - before == timedelta(hours=23)


def test_a_time_without_a_time_zone_is_rejected():
    with pytest.raises(ValueError):
        is_past_deadline(date(2027, 1, 11), PHILLY, datetime(2027, 1, 12))
