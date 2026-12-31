import codecs

import pytest

from rules.content import CRISIS, REFUSED, problem_with


def unscramble(text):
    return codecs.decode(text, "rot13")


@pytest.mark.parametrize("text", [
    "Go to class", "Finish an assignment", "Run 455 meters", "Watch Moby Dick", "Pass with cum laude",
    "Brush the Maine Coon", "Clean the cockpit", "Study Nazi Germany", "Bake a shiitake pie", "Read about Niger",
    "Grape harvest at Essex", "Therapist at 5", "Payday!", "Do 100 push-ups", "Analysis homework", "Kill all my tasks",
    "Call Scunthorpe", "Buy a cocktail dress", "Sex ed class",
])
def test_ordinary_quests_are_fine(text):
    assert problem_with(text) is None


@pytest.mark.parametrize("scrambled", [
    "shpx guvf", "SHPX", "shhhpx", "s h p x", "s.h.p.x", "sh*px", "avttre", "a1ttre", "avttref", "fu1g", "o1gpu",
    "Jngpu cbea", "juvgr  cbjre", "xvyy nyy gur wrjf", "ungr oynpx crbcyr", "nff", "@ff", "qvpx69", "fúpx fuvg!",
])
def test_blocked_words_are_caught_when_disguised(scrambled):
    assert problem_with(unscramble(scrambled)) == REFUSED


@pytest.mark.parametrize("scrambled", ["kKAnmvKk", "Uvgyre88", "frkl"])
def test_usernames_are_stricter(scrambled):
    text = unscramble(scrambled)
    assert problem_with(text) is None
    assert problem_with(text, username=True) == REFUSED


@pytest.mark.parametrize("name", ["Night Owl", "Devon", "Cassandra", "Hancock", "xX_Wolf_Xx"])
def test_ordinary_usernames_are_fine(name):
    assert problem_with(name, username=True) is None


def test_a_player_in_danger_is_pointed_to_help():
    assert problem_with("kill myself") == CRISIS
