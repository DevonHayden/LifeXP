from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

from lifexp_api.app import create_app
from lifexp_api.store import Store

NEW_YORK = {"time_zone": "America/New_York"}


class Clock:
    # 9 PM on January 11 in New York, which is already January 12 in UTC
    now = datetime(2027, 1, 12, 2, 0, tzinfo=timezone.utc)

    def __call__(self):
        return self.now


@pytest.fixture
def clock():
    return Clock()


@pytest.fixture
def database(tmp_path):
    return tmp_path / "data" / "test.db"


@pytest.fixture
def client(clock, database):
    client = TestClient(create_app(Store(database), clock))
    client.post("/api/open", json=NEW_YORK)
    return client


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
    restarted = TestClient(create_app(Store(database), clock))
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


def test_an_unknown_quest_is_not_found(client):
    assert client.post("/api/quests/nope/undo").status_code == 404


def test_choices_list_the_activities_and_what_ratings_are_worth(client):
    choices = client.get("/api/choices").json()
    assert len(choices["activities"]) == 18
    assert choices["ratings"][3] == {"rating": 4, "rank": "B", "xp_gained": 40, "xp_lost": 20, "coins": 20}
