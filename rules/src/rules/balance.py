"""Every number that balances the game. Change them here and nowhere else."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Reward:
    xp_gained: int
    xp_lost: int
    coins: int


# Ratings are stored as 1 to 5. How they look on screen is a separate choice.
REWARDS = {
    1: Reward(xp_gained=10, xp_lost=5, coins=5),
    2: Reward(xp_gained=20, xp_lost=10, coins=10),
    3: Reward(xp_gained=30, xp_lost=15, coins=15),
    4: Reward(xp_gained=40, xp_lost=20, coins=20),
    5: Reward(xp_gained=60, xp_lost=30, coins=30),
}

RANK_LETTERS = {1: "E", 2: "D", 3: "C", 4: "B", 5: "A"}

# Level 2 needs FIRST_LEVEL_XP. Each level after that needs LEVEL_XP_STEP more
# than the one before it: 100, 150, 200 and so on.
FIRST_LEVEL_XP = 100
LEVEL_XP_STEP = 50

# A quest can still be marked until the end of this many days after its date.
GRACE_DAYS = 1


def reward_for(rating: int) -> Reward:
    if rating not in REWARDS:
        raise ValueError(f"rating must be one of {sorted(REWARDS)}, got {rating!r}")
    return REWARDS[rating]


def as_stars(rating: int) -> str:
    reward_for(rating)
    return "★" * rating


def as_rank(rating: int) -> str:
    reward_for(rating)
    return RANK_LETTERS[rating]
