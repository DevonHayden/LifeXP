"""Keeps racist and inappropriate words out of everything a player types.

The words are in blocked_words.json, scrambled with ROT13 so nobody has to read
them. A list can't catch everything, so it needs reports and an AI check beside it
before players can see each other's names.
"""

import codecs
import json
import re
import unicodedata
from pathlib import Path

REFUSED = "That isn't allowed here. Use different words."
CRISIS = (
    "This doesn't belong on a quest list. If you might hurt yourself, talk to someone now. "
    "In the US, call or text 988, any time."
)

_LOOKALIKES = str.maketrans("аеорсухіїј", "aeopcyxiij")  # Cyrillic letters that look Latin
_SYMBOLS = str.maketrans("013457@$!|", "oieastasil", "*")


def _load() -> dict[str, list[str]]:
    lists = json.loads(Path(__file__).with_name("blocked_words.json").read_text())
    return {name: [codecs.decode(word, "rot13") for word in words] for name, words in lists.items()}


def _any_of(words: list[str]) -> str:
    """Matches any of the words, however many times a letter is repeated."""
    return "|".join("".join(r"\s+" if letter == " " else f"{letter}+" for letter in word) for word in words)


_WORDS = _load()
_ALLOWED = re.compile(rf"\b(?:{'|'.join(_WORDS['allowed'])})")
_BLOCKED = re.compile(
    rf"{_any_of(_WORDS['inside'])}"
    rf"|\b(?:{_any_of(_WORDS['whole'])})(?:e?s|z)?\b"
    rf"|\b(?:{'|'.join(_WORDS['threats'])})\s+(?:all\s+)?(?:the\s+|those\s+)?(?:{'|'.join(_WORDS['groups'])})\b"
)
_BLOCKED_IN_USERNAMES = re.compile(_any_of(_WORDS["username"]))
_CRISIS = re.compile(rf"\b(?:{_any_of(_WORDS['crisis'])})\b")


def problem_with(text: str, username: bool = False) -> str | None:
    """Why the text can't be used, or None if it's fine. Usernames are stricter."""
    for reading in _readings(text):
        if _CRISIS.search(reading):
            return CRISIS
        reading = _ALLOWED.sub(" ", reading)
        if _BLOCKED.search(reading) or (username and _BLOCKED_IN_USERNAMES.search(reading)):
            return REFUSED
    return None


def _readings(text: str) -> list[str]:
    """The text as plain letters, with symbols read as spaces and then as letters."""
    plain = unicodedata.normalize("NFKD", text)
    plain = "".join(letter for letter in plain if not unicodedata.combining(letter)).casefold().translate(_LOOKALIKES)
    # "sh1t" hides a letter, but "455" is only a number.
    swapped = " ".join(
        word.translate(_SYMBOLS) if re.search("[a-z]", word) else word for word in plain.split()
    )
    readings = []
    for reading in (plain, swapped):
        letters = re.sub("[^a-z]+", " ", reading.replace("'", ""))
        # Joins letters typed one at a time, such as "b a d".
        readings.append(re.sub(r"\b(?:[a-z] ){2,}[a-z]\b", lambda match: match[0].replace(" ", ""), letters))
    return readings
