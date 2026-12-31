import pytest

from rules.levels import level_for, xp_to_reach, xp_until_next_level


@pytest.mark.parametrize(
    ("level", "total"), [(1, 0), (2, 100), (3, 250), (4, 450), (5, 700), (10, 2700)]
)
def test_xp_to_reach_each_level(level, total):
    assert xp_to_reach(level) == total


@pytest.mark.parametrize(
    ("total_xp", "level"), [(0, 1), (99, 1), (100, 2), (249, 2), (250, 3), (2700, 10)]
)
def test_level_changes_exactly_at_the_boundary(total_xp, level):
    assert level_for(total_xp) == level


def test_impossible_values_are_rejected():
    with pytest.raises(ValueError):
        level_for(-1)
    with pytest.raises(ValueError):
        xp_to_reach(0)


@pytest.mark.parametrize(
    ("total_xp", "remaining"),
    [
        (0, 100),  # a new player needs 100 XP for level 2
        (40, 60),
        (99, 1),
        (100, 150),  # just reached level 2, so level 3 is next
        (250, 200),
    ],
)
def test_xp_until_next_level(total_xp, remaining):
    assert xp_until_next_level(total_xp) == remaining
