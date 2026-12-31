"""What players can wear and stand in front of, what it costs, and how buying works."""

from dataclasses import dataclass

from rules.ledger import Entry, Ledger
from rules.quests import NotAllowed


@dataclass(frozen=True)
class Item:
    id: str
    name: str
    kind: str  # "character", "top" or "background"; a player uses one of each
    price: int  # in coins; free items are owned from the start
    group: str | None = None  # a heading within the kind


# A week with 10 classes and 3 shifts earns 210 coins.
ITEMS = {
    item.id: item
    for item in (
        Item("man", "Male", "character", 0),
        Item("woman", "Female", "character", 0),
        Item("wolf", "Wolf", "character", 300),
        Item("hoodie", "Blank hoodie", "top", 0),
        Item("tee", "Stripe tee", "top", 60),
        Item("tank", "Red tank", "top", 90),
        Item("longsleeve", "Green long sleeve", "top", 120),
        Item("steel", "Steel", "background", 0, "Basic"),
        Item("graphite", "Graphite", "background", 0, "Basic"),
        Item("crimson", "Crimson", "background", 0, "Basic"),
        Item("philadelphia", "Philadelphia", "background", 100, "Around the world"),
        Item("new-york", "New York", "background", 150, "Around the world"),
        Item("paris", "Paris", "background", 150, "Around the world"),
        Item("giza", "Giza", "background", 150, "Around the world"),
        Item("tokyo", "Tokyo", "background", 200, "Around the world"),
        Item("retro-grid", "Retro Grid", "background", 150, "Straight out of a story"),
        Item("center-court", "Center Court", "background", 200, "Straight out of a story"),
        Item("night-watch", "Night Watch", "background", 200, "Straight out of a story"),
        Item("neon-district", "Neon District", "background", 250, "Straight out of a story"),
        Item("final-form", "Final Form", "background", 250, "Straight out of a story"),
    )
}


def owns(ledger: Ledger, item: Item) -> bool:
    return item.price == 0 or ledger.get(_key(item)) is not None


def buy(ledger: Ledger, item: Item) -> None:
    """Pay for an item once. Buying something already owned costs nothing."""
    if owns(ledger, item):
        return
    missing = item.price - ledger.total_coins
    if missing > 0:
        raise NotAllowed(f"You need {missing} more {'coin' if missing == 1 else 'coins'} for that.")
    ledger.add(Entry(_key(item), 0, -item.price, f"Bought: {item.name}"))


def check_can_use(ledger: Ledger, item: Item) -> None:
    if not owns(ledger, item):
        raise NotAllowed("Buy it in the shop first.")


def _key(item: Item) -> str:
    return f"buy:{item.id}"
