import pytest

from rules.player import MAX_USERNAME_LENGTH, clean_password, clean_username
from rules.quests import NotAllowed


def test_extra_spaces_are_removed():
    assert clean_username("  Night   Owl ") == "Night Owl"


@pytest.mark.parametrize("name", ["", "   ", "x" * (MAX_USERNAME_LENGTH + 1)])
def test_empty_and_long_usernames_are_refused(name):
    with pytest.raises(NotAllowed):
        clean_username(name)


@pytest.mark.parametrize("password", ["", "1234567", "x" * 201])
def test_short_and_very_long_passwords_are_refused(password):
    with pytest.raises(NotAllowed):
        clean_password(password)
    assert clean_password("12345678") == "12345678"
