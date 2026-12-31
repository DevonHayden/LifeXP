"""The rules for a player's username."""

from rules.content import problem_with
from rules.quests import NotAllowed

MAX_USERNAME_LENGTH = 20


def clean_username(name: str) -> str:
    """The name to save, with extra spaces taken out."""
    name = " ".join(name.split())
    if not name:
        raise NotAllowed("Type a username first.")
    if len(name) > MAX_USERNAME_LENGTH:
        raise NotAllowed(f"Keep your username to {MAX_USERNAME_LENGTH} characters or fewer.")
    if problem := problem_with(name, username=True):
        raise NotAllowed(problem)
    return name
