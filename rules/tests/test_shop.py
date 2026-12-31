from datetime import date, datetime, timezone

import pytest

from rules.ledger import Entry, Ledger
from rules.quests import NotAllowed, Quest, Result, settle, undo
from rules.shop import ITEMS, buy, check_can_use, owns


def ledger_with(coins, xp=500):
    ledger = Ledger()
    ledger.add(Entry("start", xp, coins, "Starting point"))
    return ledger


def test_free_items_are_owned_from_the_start():
    assert {item.id for item in ITEMS.values() if owns(Ledger(), item)} == {
        "man", "woman", "hoodie", "steel", "graphite", "crimson",
    }


def test_buying_spends_coins_once_and_never_xp():
    ledger = ledger_with(coins=100)
    buy(ledger, ITEMS["tee"])
    buy(ledger, ITEMS["tee"])
    assert owns(ledger, ITEMS["tee"])
    assert (ledger.total_coins, ledger.total_xp) == (40, 500)


def test_buying_needs_enough_coins():
    ledger = ledger_with(coins=59)
    with pytest.raises(NotAllowed, match="1 more coin for"):
        buy(ledger, ITEMS["tee"])
    assert ledger.total_coins == 59


def test_an_item_must_be_owned_before_use():
    with pytest.raises(NotAllowed):
        check_can_use(Ledger(), ITEMS["wolf"])


def test_spent_coins_cannot_be_undone():
    now = datetime(2027, 1, 11, 20, 0, tzinfo=timezone.utc)
    quest = Quest("shift", "Work a shift", 4, date(2027, 1, 11), "America/New_York")
    ledger = ledger_with(coins=40)
    settle(ledger, quest, Result.DONE, now)
    buy(ledger, ITEMS["tee"])
    with pytest.raises(NotAllowed, match="spent"):
        undo(ledger, quest, now)
    assert ledger.total_coins == 0
