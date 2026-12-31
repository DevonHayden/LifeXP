from dataclasses import replace
from datetime import date, datetime, timezone

import pytest

from rules.ledger import Entry, Ledger
from rules.levels import level_for
from rules.quests import (
    NotAllowed,
    Quest,
    Result,
    can_undo,
    move,
    new_quest,
    outcome,
    settle,
    settle_overdue,
    undo,
)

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


def test_a_cancelled_quest_changes_nothing():
    ledger = ledger_with(xp=200, coins=50)
    settle(ledger, quest(), Result.CANCELLED, ON_TIME)
    assert (ledger.total_xp, ledger.total_coins) == (200, 50)


def test_a_quest_cannot_be_missed_early_or_finished_late():
    ledger = Ledger()
    with pytest.raises(NotAllowed):
        settle(ledger, quest(), Result.MISSED, ON_TIME)
    with pytest.raises(NotAllowed):
        settle(ledger, quest(), Result.DONE, TOO_LATE)
    assert ledger.entries == ()


def test_the_history_explains_the_total():
    ledger = Ledger()
    settle(ledger, quest(4, "shift-1"), Result.DONE, ON_TIME)
    settle(ledger, quest(1, "laundry-1"), Result.MISSED, TOO_LATE)
    assert [entry.xp for entry in ledger.entries] == [40, -5]
    assert ledger.total_xp == 35


def test_undo_takes_back_the_reward_and_reopens_the_quest():
    ledger = ledger_with(xp=70, coins=10)
    settle(ledger, quest(), Result.DONE, ON_TIME)
    undo(ledger, quest(), ON_TIME)
    assert (ledger.total_xp, ledger.total_coins) == (70, 10)
    assert outcome(ledger, quest()) is None
    assert len(ledger.entries) == 3  # the history keeps both steps


def test_undoing_twice_takes_the_reward_back_once():
    ledger = ledger_with(xp=70)
    settle(ledger, quest(), Result.DONE, ON_TIME)
    undo(ledger, quest(), ON_TIME)
    undo(ledger, quest(), ON_TIME)
    assert ledger.total_xp == 70


def test_a_quest_can_be_finished_again_after_undo():
    ledger = Ledger()
    settle(ledger, quest(), Result.CANCELLED, ON_TIME)
    undo(ledger, quest(), ON_TIME)
    settle(ledger, quest(), Result.DONE, ON_TIME)
    assert ledger.total_xp == 40
    assert outcome(ledger, quest()).result == Result.DONE


def test_undo_never_goes_below_zero():
    ledger = Ledger()
    today = Quest("today", "Do laundry", 1, date(2027, 1, 13), "America/New_York")
    settle(ledger, today, Result.DONE, TOO_LATE)  # +10
    settle(ledger, quest(rating=1), Result.MISSED, TOO_LATE)  # -5
    undo(ledger, today, TOO_LATE)
    assert ledger.total_xp == 0


def test_a_missed_quest_cannot_be_undone():
    ledger = ledger_with(xp=70)
    settle(ledger, quest(), Result.MISSED, TOO_LATE)
    assert not can_undo(ledger, quest(), TOO_LATE)
    with pytest.raises(NotAllowed):
        undo(ledger, quest(), TOO_LATE)


def test_moving_a_quest_keeps_everything_but_the_date():
    moved = move(Ledger(), quest(), date(2027, 1, 20), ON_TIME)
    assert moved == Quest("shift-1", "Work a shift", 4, date(2027, 1, 20), "America/New_York")


def test_a_quest_cannot_move_to_the_past_or_after_it_is_settled():
    ledger = Ledger()
    with pytest.raises(NotAllowed):
        move(ledger, quest(), date(2027, 1, 10), ON_TIME)
    with pytest.raises(NotAllowed):
        move(ledger, quest(), date(2027, 1, 20), TOO_LATE)
    settle(ledger, quest(), Result.DONE, ON_TIME)
    with pytest.raises(NotAllowed):
        move(ledger, quest(), date(2027, 1, 20), ON_TIME)


def test_overdue_quests_are_missed_once_and_open_ones_are_left_alone():
    ledger = ledger_with(xp=70)
    later = Quest("later", "Go to class", 3, date(2027, 1, 13), "America/New_York")
    finished = quest(quest_id="shift-2")
    settle(ledger, finished, Result.DONE, ON_TIME)
    quests = [later, quest(), finished]
    assert [entry.reason for entry in settle_overdue(ledger, quests, TOO_LATE)] == ["Work a shift: missed"]
    assert settle_overdue(ledger, quests, TOO_LATE) == []


def test_a_new_quest_gets_a_tidy_name():
    assert new_quest(replace(quest(), name="  Work   a shift "), ON_TIME) == quest()


@pytest.mark.parametrize("change", [{"name": "  "}, {"name": "x" * 61}, {"date": date(2027, 1, 10)}])
def test_a_new_quest_needs_a_name_and_a_date_that_has_not_passed(change):
    with pytest.raises(NotAllowed):
        new_quest(replace(quest(), **change), ON_TIME)
