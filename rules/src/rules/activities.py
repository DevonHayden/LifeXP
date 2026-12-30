"""The default activities a player can pick from. Ratings are suggestions."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Activity:
    name: str
    category: str
    rating: int


DEFAULT_ACTIVITIES = (
    Activity("Make your bed", "Home", 1),
    Activity("Do the dishes", "Home", 1),
    Activity("Do laundry", "Home", 1),
    Activity("Buy groceries", "Home", 2),
    Activity("Clean your room", "Home", 2),
    Activity("Read for 20 minutes", "Growth", 1),
    Activity("Practice a skill or hobby", "Growth", 2),
    Activity("Go to the gym", "Health", 2),
    Activity("Go for a walk", "Health", 1),
    Activity("Get 8 hours of sleep", "Health", 2),
    Activity("Hang out with friends", "Social", 2),
    Activity("Call family", "Social", 1),
    Activity("Go to class", "School", 3),
    Activity("Study for an hour", "School", 3),
    Activity("Finish an assignment", "School", 4),
    Activity("Take an exam", "School", 5),
    Activity("Work a shift", "Work", 4),
    Activity("Apply for a job", "Work", 3),
)
