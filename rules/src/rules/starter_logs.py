"""Ready-made quest logs, so a player doesn't have to list their whole life.

A log is only a suggestion. The player changes or removes its quests before adding it.
"""

from dataclasses import dataclass

EVERY_DAY = ("mon", "tue", "wed", "thu", "fri", "sat", "sun")
WEEKDAYS = EVERY_DAY[:5]


@dataclass(frozen=True)
class StarterQuest:
    name: str
    rating: int
    days: tuple[str, ...] = ()  # empty means one time
    ask_days: bool = False  # only the player knows these, and a wrong day would cost XP
    titles: int = 0  # how many titles to fill in, such as books


@dataclass(frozen=True)
class StarterLog:
    name: str
    about: str
    quests: tuple[StarterQuest, ...]


STARTER_LOGS = (
    StarterLog("Book Worm", "Input: pages. Output: a better mind.", (
        StarterQuest("Read for 1 hour", 2, EVERY_DAY),
        StarterQuest("Study for 1 hour", 3, WEEKDAYS),
        StarterQuest("Find 3 new series to read", 1, titles=3),
    )),
    StarterLog("Scholar", "Attend. Study. Repeat.", (
        StarterQuest("Go to class", 3, ask_days=True),
        StarterQuest("Study for 2 hours", 4, ("mon", "wed", "sat")),
        StarterQuest("Make a study guide", 3),
    )),
    StarterLog("Workaholic", "Time converted to money. Efficient.", (
        StarterQuest("Go to work", 4, ask_days=True),
        StarterQuest("Pick up overtime", 4),
        StarterQuest("Put money into savings", 2),
    )),
    StarterLog("Athlete", "Your body is hardware. Maintain it.", (
        StarterQuest("Go to the gym", 2, ("mon", "wed", "fri")),
        StarterQuest("Go for a walk", 1, ("tue", "thu", "sat")),
        StarterQuest("Get 8 hours of sleep", 2, EVERY_DAY),
    )),
    StarterLog("King of My Castle", "Disorder detected. Rule it.", (
        StarterQuest("Cook a meal", 2, EVERY_DAY),
        StarterQuest("Do the dishes", 1, EVERY_DAY),
        StarterQuest("Journal", 1, EVERY_DAY),
        StarterQuest("Clean your room", 2, ("sat",)),
        StarterQuest("Fold clothes", 1, ("sun",)),
    )),
    StarterLog("Socialite", "Humans require contact. Schedule it.", (
        StarterQuest("Call family", 1, ("sun",)),
        StarterQuest("Hang out with friends", 2, ("sat",)),
        StarterQuest("Message someone you miss", 1),
    )),
)
