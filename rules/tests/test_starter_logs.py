from datetime import date, datetime, timezone

import pytest

from rules.plans import DAYS
from rules.quests import NotAllowed, Quest, name_titles, new_quest
from rules.starter_logs import STARTER_LOGS

NOW = datetime(2027, 1, 11, 17, tzinfo=timezone.utc)
HUNT = Quest("hunt", "Find 3 new series", 1, date(2027, 1, 11), "UTC", titles=("", "", ""))


@pytest.mark.parametrize("log", STARTER_LOGS, ids=lambda log: log.name)
def test_every_suggested_quest_can_be_added(log):
    assert len({quest.name for quest in log.quests}) == len(log.quests)
    for quest in log.quests:
        assert new_quest(Quest("id", quest.name, quest.rating, NOW.date(), "UTC"), NOW).name == quest.name
        assert set(quest.days) <= set(DAYS)
        assert not (quest.titles and (quest.days or quest.ask_days))


def test_titles_are_tidied_and_can_be_left_blank():
    assert name_titles(HUNT, ["  Dune   Saga ", "", "Redwall"]).titles == ("Dune Saga", "", "Redwall")


@pytest.mark.parametrize("titles", [["one"], ["a", "b", "c", "d"], ["x" * 81, "", ""]])
def test_titles_must_fit_the_quest(titles):
    with pytest.raises(NotAllowed):
        name_titles(HUNT, titles)
