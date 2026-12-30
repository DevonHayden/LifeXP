import pytest

from rules.activities import DEFAULT_ACTIVITIES
from rules.balance import REWARDS, as_rank, as_stars, reward_for


def test_harder_quests_are_worth_more_and_cost_more_to_miss():
    ordered = [REWARDS[rating] for rating in sorted(REWARDS)]
    for easier, harder in zip(ordered, ordered[1:]):
        assert easier.xp_gained < harder.xp_gained
        assert easier.xp_lost < harder.xp_lost
        assert easier.coins < harder.coins


def test_missing_a_quest_never_costs_more_than_finishing_it_earns():
    assert all(reward.xp_lost < reward.xp_gained for reward in REWARDS.values())


def test_the_same_rating_can_be_shown_as_stars_or_a_rank():
    assert as_stars(2) == "★★"
    assert as_rank(2) == "D"
    assert all(as_rank(rating) for rating in REWARDS)


@pytest.mark.parametrize("rating", [0, 6, -1])
def test_unknown_ratings_are_rejected(rating):
    with pytest.raises(ValueError):
        reward_for(rating)


def test_default_activities_have_valid_ratings_and_unique_names():
    for activity in DEFAULT_ACTIVITIES:
        reward_for(activity.rating)
    names = [activity.name for activity in DEFAULT_ACTIVITIES]
    assert len(names) == len(set(names))
