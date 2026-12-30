from datetime import date, datetime, timezone

import pytest

from rules.ledger import Entry, Ledger
from rules.levels import level_for
from rules.quests import Quest, Result, WrongTime, settle

ON_TIME = datetime(2027, 1, 11, 20, 0, tzinfo=timezone.utc)
TOO_LATE = datetime(2027, 1, 13, 5, 0, tzinfo=timezone.utc)


def quest(rating=4, quest_id="shift-1"):
    return Quest(quest_id, "Work a shift", rating, date(2027, 1, 11), "America/New_York")


def ledger_with(xp, coins=0):
    ledger = Ledger()
    ledger.add(Entry("start", xp, coins, "Starting point"))
    return ledger


def test_finishing_a_quest_earns_xp_and_coins():
    ledger = Ledger()
    settle(ledger, quest(), Result.DONE, ON_TIME)
    assert (ledger.total_xp, ledger.total_coins) == (40, 20)


def test_tapping_done_twice_counts_once():
    ledger = Ledger()
    first = settle(ledger, quest(), Result.DONE, ON_TIME)
    second = settle(ledger, quest(), Result.DONE, ON_TIME)
    assert first == second
    assert ledger.total_xp == 40


def test_the_hourly_check_cannot_punish_a_finished_quest():
    ledger = Ledger()
    settle(ledger, quest(), Result.DONE, ON_TIME)
    settle(ledger, quest(), Result.MISSED, TOO_LATE)
    assert ledger.total_xp == 40


def test_missing_a_quest_costs_xp_but_no_coins():
    ledger = ledger_with(xp=200, coins=50)
    settle(ledger, quest(), Result.MISSED, TOO_LATE)
    assert (ledger.total_xp, ledger.total_coins) == (180, 50)


@pytest.mark.parametrize("starting_xp", [0, 5, 100, 110, 250])
def test_missing_a_quest_never_loses_a_level(starting_xp):
    ledger = ledger_with(xp=starting_xp)
    settle(ledger, quest(rating=5), Result.MISSED, TOO_LATE)
    assert ledger.total_xp >= 0
    assert level_for(ledger.total_xp) == level_for(starting_xp)


def test_an_excused_quest_changes_nothing():
    ledger = ledger_with(xp=200, coins=50)
    settle(ledger, quest(), Result.EXCUSED, ON_TIME)
    assert (ledger.total_xp, ledger.total_coins) == (200, 50)


def test_a_quest_cannot_be_missed_early_or_finished_late():
    ledger = Ledger()
    with pytest.raises(WrongTime):
        settle(ledger, quest(), Result.MISSED, ON_TIME)
    with pytest.raises(WrongTime):
        settle(ledger, quest(), Result.DONE, TOO_LATE)
    assert ledger.entries == ()


def test_the_history_explains_the_total():
    ledger = Ledger()
    settle(ledger, quest(4, "shift-1"), Result.DONE, ON_TIME)
    settle(ledger, quest(1, "laundry-1"), Result.MISSED, TOO_LATE)
    assert [entry.xp for entry in ledger.entries] == [40, -5]
    assert ledger.total_xp == 35
