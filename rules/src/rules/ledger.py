"""The history of every XP and coin change. Totals come from adding it up."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Entry:
    key: str  # what caused the change; the same cause can only count once
    xp: int
    coins: int
    reason: str


class Ledger:
    """An in-memory ledger. The database version will make `key` unique."""

    def __init__(self) -> None:
        self._entries: dict[str, Entry] = {}

    def get(self, key: str) -> Entry | None:
        return self._entries.get(key)

    def add(self, entry: Entry) -> Entry:
        """Save the entry, or return the saved one if this cause already counted."""
        return self._entries.setdefault(entry.key, entry)

    @property
    def entries(self) -> tuple[Entry, ...]:
        return tuple(self._entries.values())

    @property
    def total_xp(self) -> int:
        return sum(entry.xp for entry in self._entries.values())

    @property
    def total_coins(self) -> int:
        return sum(entry.coins for entry in self._entries.values())
