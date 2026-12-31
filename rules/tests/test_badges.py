from datetime import date, datetime, timedelta, timezone

import pytest

from rules import payday
from rules.badges import BADGES, best_streak, progress, use_payday
from rules.ledger import Ledger
from rules.quests import NotAllowed, Quest, Result, settle, undo

NOW = datetime(2027, 1, 11, 20, tzinfo=timezone.utc)


def quests(name, days, each=1):
    return [
        Quest(f"{name}{day}-{copy}", name, 4, date(2027, 1, 1) + timedelta(days=day), "UTC")
        for day in range(days) for copy in range(each)
    ]


@pytest.mark.parametrize(("name", "counts"), [
    ("Go to work", 1), ("Work a shift", 1), ("Pick up overtime", 1), ("Work at the library", 1),
    ("Work out", 0), ("Do homework", 0),
])
def test_which_quests_count_as_work(name, counts):
    assert progress(Ledger(), quests(name, 1), 0)["work"] == counts


def test_a_day_of_work_counts_once():
    assert progress(Ledger(), quests("Go to work", 3, each=4), 0)["work"] == 3


def test_a_badge_keeps_a_streak_that_ended():
    assert best_streak(["done", "done", "cancelled", "done", "missed", "done", None]) == 3


def test_every_badge_follows_a_number():
    assert {badge.counts for badge in BADGES} <= set(progress(Ledger(), [], 0))
    assert len({badge.id for badge in BADGES}) == len(BADGES)


def test_payday_doubles_xp_for_a_full_day_and_nothing_else():
    ledger = Ledger()
    use_payday(ledger, 10, NOW)
    first, second = quests("Go to work", 2)
    first, second = (Quest(q.id, q.name, 4, NOW.date(), "UTC") for q in (first, second))
    entry = settle(ledger, first, Result.DONE, NOW + timedelta(hours=23))
    assert (entry.xp, entry.coins) == (80, 20)
    assert settle(ledger, second, Result.DONE, NOW + timedelta(hours=24)).xp == 40


def test_undoing_takes_back_the_doubled_xp():
    ledger = Ledger()
    use_payday(ledger, 10, NOW)
    quest = Quest("a", "Go to work", 4, NOW.date(), "UTC")
    settle(ledger, quest, Result.DONE, NOW)
    undo(ledger, quest, NOW)
    assert ledger.total_xp == 0


def test_every_ten_work_days_earn_one_payday():
    ledger = Ledger()
    with pytest.raises(NotAllowed):
        use_payday(ledger, 9, NOW)
    use_payday(ledger, 20, NOW)
    with pytest.raises(NotAllowed):
        use_payday(ledger, 20, NOW + timedelta(hours=1))
    assert payday.ready(ledger, 20) == 1
    use_payday(ledger, 20, NOW + timedelta(hours=25))
    assert payday.ready(ledger, 20) == 0
