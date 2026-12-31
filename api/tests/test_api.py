import os
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

from lifexp_api import store
from lifexp_api.app import create_app, database_address, start
from lifexp_api.store import STEPS, Store

NEW_YORK = {"time_zone": "America/New_York"}
OWL = {"username": "Night Owl", "password": "correct horse"}

# GitHub also runs every test on Postgres, the database used online.
POSTGRES = os.environ.get("TEST_DATABASE_URL")


class Clock:
    # 9 PM on January 11 in New York, which is already January 12 in UTC
    now = datetime(2027, 1, 12, 2, 0, tzinfo=timezone.utc)

    def __call__(self):
        return self.now


@pytest.fixture(autouse=True)
def quick_passwords(monkeypatch):
    monkeypatch.setattr(store, "PASSWORD_COST", 2)


@pytest.fixture
def clock():
    return Clock()


@pytest.fixture
def database(tmp_path):
    if not POSTGRES:
        return tmp_path / "data" / "test.db"
    import psycopg

    with psycopg.connect(POSTGRES, autocommit=True) as connection:
        connection.execute("DROP SCHEMA public CASCADE; CREATE SCHEMA public")
    return POSTGRES


@pytest.fixture
def client(clock, database):
    client = TestClient(create_app(Store(database), clock))
    assert client.post("/api/account", json=OWL).status_code == 200
    client.post("/api/open", json=NEW_YORK)
    return client


def restart(client, clock, database):
    """The server starts again, and the same browser comes back."""
    return TestClient(create_app(Store(database), clock), cookies=client.cookies)


def add(client, **changes):
    body = {"name": "Work a shift", "rating": 4, "date": "2027-01-11", **changes}
    response = client.post("/api/quests", json=body)
    assert response.status_code == 200, response.text
    return next(quest for quest in response.json()["quests"] if quest["name"] == body["name"])


def set_result(client, quest, result="done"):
    return client.post(f"/api/quests/{quest['id']}/result", json={"result": result})


def test_a_new_player_starts_at_level_one_with_no_quests(client):
    state = client.post("/api/open", json=NEW_YORK).json()
    assert state["date"] == "2027-01-11"
    assert state["quests"] == []
    assert state["player"] == {
        "xp": 0, "coins": 0, "level": 1, "level_xp": 0, "level_size": 100, "xp_to_next": 100,
        "best_streak": 0, "character": "man", "top": "hoodie", "background": "steel", "username": "Night Owl", "intro_done": False,
    }


def test_adding_and_finishing_a_quest(client):
    quest = add(client, start_time="17:00")
    assert (quest["rank"], quest["xp_gained"], quest["result"]) == ("B", 40, None)
    state = set_result(client, quest).json()
    assert state["player"]["xp"] == 40
    assert state["player"]["xp_to_next"] == 60
    assert state["quests"][0]["result"] == "done"
    assert state["history"][0]["reason"] == "Work a shift: done"


def test_progress_is_still_there_after_a_restart(client, clock, database):
    set_result(client, add(client))
    restarted = restart(client, clock, database)
    assert restarted.post("/api/open", json=NEW_YORK).json()["player"]["xp"] == 40


def test_done_sent_many_times_at_once_counts_once(client):
    quest = add(client)
    with ThreadPoolExecutor(8) as pool:
        responses = list(pool.map(lambda _: set_result(client, quest), range(16)))
    assert {response.status_code for response in responses} == {200}
    assert {response.json()["player"]["xp"] for response in responses} == {40}


def test_undo_then_cancel(client):
    quest = add(client)
    set_result(client, quest)
    undone = client.post(f"/api/quests/{quest['id']}/undo").json()
    assert (undone["player"]["xp"], undone["quests"][0]["result"]) == (0, None)
    cancelled = set_result(client, quest, "cancelled").json()
    assert (cancelled["player"]["xp"], cancelled["quests"][0]["result"]) == (0, "cancelled")


def test_moving_a_quest(client):
    quest = add(client)
    state = client.post(f"/api/quests/{quest['id']}/move", json={"date": "2027-01-15"}).json()
    assert [quest["date"] for quest in state["quests"]] == ["2027-01-15"]


def test_opening_the_app_after_the_deadline_marks_quests_missed(client, clock):
    set_result(client, add(client, name="Go to class", rating=3))
    add(client)
    clock.now += timedelta(days=2)
    state = client.post("/api/open", json=NEW_YORK).json()
    assert [entry["reason"] for entry in state["just_missed"]] == ["Work a shift: missed"]
    assert state["player"]["xp"] == 10
    assert client.post("/api/open", json=NEW_YORK).json()["just_missed"] == []


def test_a_refused_change_explains_itself_and_saves_nothing(client):
    quest = add(client)
    set_result(client, quest)
    response = client.post(f"/api/quests/{quest['id']}/move", json={"date": "2027-01-15"})
    assert response.status_code == 409
    assert response.json()["detail"] == "This quest already has a result, so it can't be moved."
    assert client.post("/api/open", json=NEW_YORK).json()["quests"][0]["date"] == "2027-01-11"


@pytest.mark.parametrize("change", [{"rating": 6}, {"date": "soon"}, {"start_time": "25:00"}])
def test_bad_details_are_refused(client, change):
    body = {"name": "Work a shift", "rating": 4, "date": "2027-01-11", **change}
    assert client.post("/api/quests", json=body).status_code == 422


def test_the_player_cannot_choose_missed_or_an_unknown_time_zone(client):
    assert set_result(client, add(client), "missed").status_code == 422
    assert client.post("/api/open", json={"time_zone": "Mars/Base"}).status_code == 422
    assert client.post("/api/open", json={"time_zone": "../secret"}).status_code == 422


def open_app(client):
    return client.post("/api/open", json=NEW_YORK).json()


def test_a_repeating_quest_builds_a_streak(client, clock):
    add(client, name="Go to the gym", rating=2, repeat_days=["mon", "tue", "wed", "fri"])
    for expected in (1, 2):
        quest = next(quest for quest in open_app(client)["quests"] if quest["result"] is None)
        state = set_result(client, quest).json()
        assert state["player"]["best_streak"] == expected
        clock.now += timedelta(days=1)
    clock.now += timedelta(days=2)  # Wednesday's quest is now past its deadline
    assert open_app(client)["player"]["best_streak"] == 0


def test_opening_again_does_not_undo_a_move_or_copy_quests(client):
    quest = add(client, repeat_days=["mon"])
    client.post(f"/api/quests/{quest['id']}/move", json={"date": "2027-01-12"})
    assert [quest["date"] for quest in open_app(client)["quests"]] == ["2027-01-12"]


def test_being_away_for_a_month_only_misses_quests_already_created(client, clock):
    add(client, rating=1, repeat_days=["mon", "tue", "wed", "thu", "fri", "sat", "sun"])
    clock.now += timedelta(days=30)
    state = open_app(client)
    assert len(state["just_missed"]) == 7
    assert state["quests"][0]["date"] == state["date"]


def test_stopping_a_repeating_quest_keeps_today(client, clock):
    quest = add(client, repeat_days=["mon", "wed"])
    state = client.post(f"/api/plans/{quest['plan_id']}/stop").json()
    assert [quest["date"] for quest in state["quests"]] == ["2027-01-11"]
    clock.now += timedelta(days=1)
    assert [quest["date"] for quest in open_app(client)["quests"]] == ["2027-01-11"]


def test_buying_a_shirt_wears_it(client):
    refused = client.post("/api/shop/tee/buy")
    assert (refused.status_code, refused.json()["detail"]) == (409, "You need 60 more coins for that.")
    for name in ("Exam 1", "Exam 2"):
        set_result(client, add(client, name=name, rating=5))
    player = client.post("/api/shop/tee/buy").json()["player"]
    assert (player["top"], player["coins"], player["xp"]) == ("tee", 0, 120)
    assert client.post("/api/shop/hoodie/use").json()["player"]["top"] == "hoodie"
    player = client.post("/api/shop/graphite/use").json()["player"]
    assert (player["background"], player["top"]) == ("graphite", "hoodie")
    assert client.post("/api/shop/tokyo/use").status_code == 409
    assert client.post("/api/shop/wolf/use").status_code == 409
    assert client.post("/api/shop/crown/buy").status_code == 404


def test_a_game_saved_by_the_first_version_still_opens(clock, tmp_path):
    path = tmp_path / "old.db"
    old = sqlite3.connect(path)
    old.executescript(STEPS[0] + """
        INSERT INTO player VALUES (1, 'America/New_York');
        INSERT INTO quests VALUES ('a', 'Do laundry', 1, '2027-01-11', 'America/New_York', NULL);
        INSERT INTO ledger VALUES (1, 'quest:a:1', 10, 5, 'Do laundry: done', 'done', '2027-01-11');
    """)
    old.close()
    client = TestClient(create_app(Store(path), clock))
    client.post("/api/account", json=OWL)  # the first account takes over the saved game
    for _ in range(2):  # the second start must not run the steps again
        client = restart(client, clock, path)
        state = open_app(client)
    assert state["player"]["xp"] == 10
    assert state["quests"][0]["result"] == "done"
    assert state["player"]["intro_done"] is True
    other = TestClient(create_app(Store(path), clock))
    other.post("/api/account", json={**OWL, "username": "Second"})
    assert open_app(other)["player"]["xp"] == 0


def test_the_introduction_is_remembered_after_a_restart(client, clock, database):
    assert client.post("/api/username", json={"username": " Day  Owl "}).json()["player"]["username"] == "Day Owl"
    assert client.post("/api/username", json={"username": " "}).status_code == 409
    client.post("/api/introduction/finish")

    restarted = restart(client, clock, database)
    player = restarted.post("/api/open", json=NEW_YORK).json()["player"]
    assert (player["username"], player["intro_done"]) == ("Day Owl", True)


def test_an_unknown_quest_is_not_found(client):
    assert client.post("/api/quests/nope/undo").status_code == 404


def test_choices_list_the_activities_and_what_ratings_are_worth(client):
    choices = client.get("/api/choices").json()
    assert len(choices["activities"]) == 18
    assert choices["ratings"][3] == {"rating": 4, "rank": "B", "xp_gained": 40, "xp_lost": 20, "coins": 20}


def test_a_ready_made_log_is_added_at_once(client):
    logs = {log["name"]: log for log in client.get("/api/choices").json()["starter_logs"]}
    picked = [
        {"name": quest["name"], "rating": quest["rating"], "date": "2027-01-11",
         "repeat_days": quest["days"], "titles": quest["titles"]}
        for quest in logs["Book Worm"]["quests"]
    ]
    quests = client.post("/api/quests/many", json={"quests": picked}).json()["quests"]
    today = {quest["name"]: quest for quest in quests if quest["date"] == "2027-01-11"}
    assert set(today) == {quest["name"] for quest in picked}

    hunt = today["Find 3 new series to read"]
    assert hunt["titles"] == ["", "", ""]
    client.post(f"/api/quests/{hunt['id']}/titles", json={"titles": ["Dune", "", " Redwall "]})
    reopened = client.post("/api/open", json=NEW_YORK).json()["quests"]
    assert next(quest for quest in reopened if quest["id"] == hunt["id"])["titles"] == ["Dune", "", "Redwall"]


def test_a_log_with_a_refused_quest_adds_nothing(client):
    good = {"name": "Read", "rating": 1, "date": "2027-01-11"}
    for bad in ({**good, "name": " "}, {**good, "titles": 2, "repeat_days": ["mon"]}):
        assert client.post("/api/quests/many", json={"quests": [good, bad]}).status_code == 409
    assert client.post("/api/open", json=NEW_YORK).json()["quests"] == []


def test_ten_days_of_work_earn_a_payday_that_doubles_xp(client, clock):
    refused = client.post("/api/items/payday/use")
    assert refused.status_code == 409
    for day in range(10):
        answer = set_result(client, add(client, name=f"Go to work {day}", date=f"2027-01-{11 + day}")).json()
        clock.now += timedelta(days=1)
    badge = next(badge for badge in answer["badges"] if badge["id"] == "payday")
    assert badge["earned"] and answer["payday"]["ready"] == 1

    answer = client.post("/api/items/payday/use").json()
    assert answer["payday"]["ready"] == 0 and answer["payday"]["active_until"]
    quest = add(client, name="Read", rating=2, date="2027-01-21")
    before = answer["player"]["xp"]
    assert quest["xp_gained"] == 40
    assert set_result(client, quest).json()["player"]["xp"] == before + 40


def test_blocked_words_are_refused_everywhere(client):
    import codecs
    bad = codecs.decode("shpx", "rot13")
    quest = {"name": bad, "rating": 1, "date": "2027-01-11"}
    assert client.post("/api/username", json={"username": bad}).status_code == 409
    assert client.post("/api/quests", json=quest).status_code == 409
    assert client.post("/api/quests", json={**quest, "repeat_days": ["mon"]}).status_code == 409
    assert client.post("/api/quests/many", json={"quests": [quest]}).status_code == 409
    hunt = add(client, name="Find a book", titles=1)
    assert client.post(f"/api/quests/{hunt['id']}/titles", json={"titles": [bad]}).status_code == 409


def test_nothing_opens_without_signing_in(database, clock):
    stranger = TestClient(create_app(Store(database), clock))
    assert stranger.post("/api/open", json=NEW_YORK).status_code == 401
    assert stranger.post("/api/quests", json={}).status_code == 422
    stranger.cookies.set("lifexp_session", "made-up")
    assert stranger.post("/api/shop/tee/buy").status_code == 401


def test_players_never_see_or_change_each_others_game(client, clock, database):
    quest = add(client)
    set_result(client, quest)
    other = TestClient(create_app(Store(database), clock))
    assert other.post("/api/account", json={"username": "night owl", "password": "another one"}).status_code == 409
    other.post("/api/account", json={"username": "Early Bird", "password": "another one"})
    state = other.post("/api/open", json=NEW_YORK).json()
    assert (state["quests"], state["history"], state["player"]["xp"]) == ([], [], 0)
    assert other.post(f"/api/quests/{quest['id']}/undo").status_code == 404
    assert other.post("/api/username", json={"username": "NIGHT OWL"}).status_code == 409
    assert open_app(client)["player"]["xp"] == 40


def test_signing_in_on_another_device_and_out_again(client, clock, database):
    set_result(client, add(client))
    phone = TestClient(create_app(Store(database), clock))
    assert phone.post("/api/session", json={**OWL, "password": "wrong"}).status_code == 409
    assert phone.post("/api/session", json={**OWL, "username": "night owl"}).status_code == 200
    assert open_app(phone)["player"]["xp"] == 40
    token = phone.cookies["lifexp_session"]
    phone.post("/api/session/end")
    phone.cookies.set("lifexp_session", token)
    assert phone.post("/api/open", json=NEW_YORK).status_code == 401
    assert open_app(client)["player"]["xp"] == 40


def test_guessing_passwords_is_stopped_for_a_while(client, clock):
    for _ in range(10):
        client.post("/api/session", json={**OWL, "password": "guess"})
    assert "15 minutes" in client.post("/api/session", json=OWL).json()["detail"]
    clock.now += timedelta(minutes=16)
    assert client.post("/api/session", json=OWL).status_code == 200


def test_a_session_ends_after_180_days(client, clock):
    clock.now += timedelta(days=181)
    assert client.post("/api/open", json=NEW_YORK).status_code == 401


def test_the_database_holds_no_password_or_token(client, database):
    if POSTGRES:
        pytest.skip("reads the file directly")
    saved = database.read_bytes()
    assert OWL["password"].encode() not in saved
    assert client.cookies["lifexp_session"].encode() not in saved


def test_the_online_cookie_needs_a_secure_connection(clock, database):
    online = TestClient(create_app(Store(database), clock, online=True), base_url="https://testserver")
    cookie = online.post("/api/account", json=OWL).headers["set-cookie"]
    assert "HttpOnly" in cookie and "Secure" in cookie and "SameSite=lax" in cookie


def test_online_without_a_database_says_what_is_missing(monkeypatch):
    for name in list(os.environ):
        if name.endswith(("DATABASE_URL", "POSTGRES_URL")):
            monkeypatch.delenv(name)
    monkeypatch.setenv("VERCEL", "1")
    answer = TestClient(start()).post("/api/open", json=NEW_YORK)
    assert (answer.status_code, "Neon" in answer.json()["detail"]) == (503, True)
    monkeypatch.setenv("STORAGE_DATABASE_URL", "postgresql://here")
    assert database_address() == "postgresql://here"
