"""Turning total XP into a level."""

from rules.balance import FIRST_LEVEL_XP, LEVEL_XP_STEP


def xp_to_reach(level: int) -> int:
    """Total XP needed to be at this level. Everyone starts at level 1."""
    if level < 1:
        raise ValueError(f"levels start at 1, got {level}")
    steps = level - 1
    return steps * FIRST_LEVEL_XP + LEVEL_XP_STEP * steps * (steps - 1) // 2


def level_for(total_xp: int) -> int:
    if total_xp < 0:
        raise ValueError(f"total XP can't be negative, got {total_xp}")
    level = 1
    while total_xp >= xp_to_reach(level + 1):
        level += 1
    return level


def xp_until_next_level(total_xp: int) -> int:
    """How much more XP the player needs to level up.

    Practice piece, not written yet. The tests are in rules/practice/test_your_turn.py.
    """
    raise NotImplementedError("Not written yet: see rules/practice/README.md")
