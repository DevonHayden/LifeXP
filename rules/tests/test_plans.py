from datetime import date

import pytest

from rules.plans import Plan, new_plan, streak, upcoming_quests
from rules.quests import NotAllowed

MONDAY = date(2027, 1, 11)


def plan(**changes):
    return Plan(**{"id": "calc", "name": "Calc II", "rating": 3, "days": ("mon", "wed"),
                   "first_date": MONDAY, "time_zone": "America/New_York", **changes})


def dates(plan, today):
    return [quest.date.day for quest in upcoming_quests(plan, today)]


def test_a_plan_makes_a_week_of_quests():
    assert dates(plan(), MONDAY) == [11, 13]
    assert dates(plan(), date(2027, 1, 12)) == [13, 18]


def test_the_same_day_always_gets_the_same_quest():
    first, second = upcoming_quests(plan(), MONDAY), upcoming_quests(plan(), date(2027, 1, 12))
    assert first[1] == second[0]
    assert first[0].id != first[1].id


def test_days_before_today_are_never_created():
    assert dates(plan(), date(2027, 2, 1)) == [1, 3]


def test_a_plan_that_starts_later_shows_its_first_quest():
    assert dates(plan(first_date=date(2027, 1, 26)), MONDAY) == [27]


def test_a_plan_stops_after_its_last_date():
    assert dates(plan(last_date=date(2027, 1, 12)), MONDAY) == [11]
    assert dates(plan(last_date=date(2027, 1, 12)), date(2027, 1, 13)) == []


def test_days_are_checked_and_put_in_order():
    assert new_plan(plan(days=("wed", "mon"))).days == ("mon", "wed")
    with pytest.raises(NotAllowed):
        new_plan(plan(days=()))


@pytest.mark.parametrize(
    ("results", "expected"),
    [
        ([], 0),
        (["done", "done"], 2),
        (["done", "missed", "done"], 1),
        (["done", "done", "missed"], 0),
        (["done", "cancelled", "done"], 2),  # a cancelled class doesn't break it
        (["done", None], 1),  # today's quest is still open
    ],
)
def test_streak(results, expected):
    assert streak(results) == expected
