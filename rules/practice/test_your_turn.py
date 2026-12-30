import pytest

from rules.levels import xp_until_next_level


@pytest.mark.parametrize(
    ("total_xp", "remaining"),
    [
        (0, 100),  # a new player needs 100 XP for level 2
        (40, 60),  # one work shift done
        (99, 1),
        (100, 150),  # just reached level 2, so level 3 is next
        (250, 200),
    ],
)
def test_xp_until_next_level(total_xp, remaining):
    assert xp_until_next_level(total_xp) == remaining
