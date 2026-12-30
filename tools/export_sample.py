"""Write the sample data the screens use, with numbers from the real rules.

Run from the project folder: python tools/export_sample.py
"""

import json
import sys
from dataclasses import asdict
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "rules" / "src"))

from rules.balance import REWARDS, as_rank  # noqa: E402
from rules.ledger import Entry, Ledger  # noqa: E402
from rules.levels import xp_to_reach  # noqa: E402
from rules.quests import Quest, Result, settle  # noqa: E402

ZONE = "America/New_York"


def at(day: int, hour: int) -> datetime:
    return datetime(2027, 1, day, hour, tzinfo=ZoneInfo(ZONE))


def sample_history() -> Ledger:
    ledger = Ledger()
    ledger.add(Entry("before", 225, 25, "Before this week"))
    done = [
        (Quest("study-1", "Study for an hour", 3, date(2027, 1, 11), ZONE), at(11, 20)),
        (Quest("calc-1", "Calc II", 3, date(2027, 1, 12), ZONE), at(12, 12)),
    ]
    for quest, when in done:
        settle(ledger, quest, Result.DONE, when)
    settle(ledger, Quest("club-1", "Coding club", 3, date(2027, 1, 11), ZONE), Result.MISSED, at(13, 0))
    settle(ledger, Quest("exam-1", "Placement exam", 5, date(2027, 1, 13), ZONE), Result.DONE, at(13, 15))
    return ledger


def sample_quests() -> list[dict]:
    rows = [
        ("laundry-2", "Do laundry", 1, date(2027, 1, 13), None),
        ("calc-2", "Calc II", 3, date(2027, 1, 14), "09:30"),
        ("data-1", "Data Structures", 3, date(2027, 1, 14), "12:30"),
        ("gym-1", "Go to the gym", 2, date(2027, 1, 14), None),
        ("shift-1", "Work a shift", 4, date(2027, 1, 14), "17:00"),
    ]
    return [
        {
            "id": quest_id,
            "name": name,
            "rating": rating,
            "rank": as_rank(rating),
            "date": day.isoformat(),
            "start_time": start,
            "result": None,
            **asdict(REWARDS[rating]),
        }
        for quest_id, name, rating, day, start in rows
    ]


def main() -> None:
    ledger = sample_history()
    sample = {
        "today": "2027-01-14",
        "history": [asdict(entry) for entry in ledger.entries],
        "quests": sample_quests(),
        "level_starts": [xp_to_reach(level) for level in range(1, 12)],
    }
    path = ROOT / "web" / "src" / "sample-data.json"
    path.write_text(json.dumps(sample, indent=2) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
