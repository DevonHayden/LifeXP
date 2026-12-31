"""The rules for a player's username and password."""

from rules.content import problem_with
from rules.quests import NotAllowed

MAX_USERNAME_LENGTH = 20
MIN_PASSWORD_LENGTH = 8
MAX_PASSWORD_LENGTH = 200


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


def clean_password(password: str) -> str:
    if len(password) < MIN_PASSWORD_LENGTH:
        raise NotAllowed(f"Use at least {MIN_PASSWORD_LENGTH} characters for your password.")
    if len(password) > MAX_PASSWORD_LENGTH:
        raise NotAllowed(f"Keep your password to {MAX_PASSWORD_LENGTH} characters or fewer.")
    return password
