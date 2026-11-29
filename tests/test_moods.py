from datetime import date, datetime

from tests.helpers import insert_entry, user_id_for

DAY = date(2026, 1, 10)


def _at(hour: int = 12) -> datetime:
    return datetime(DAY.year, DAY.month, DAY.day, hour)


def test_trends_average_mood_per_day(client, auth):
    headers = auth("mood1@example.com")
    uid = user_id_for("mood1@example.com")
    insert_entry(uid, 4, _at(9))
    insert_entry(uid, 8, _at(18))

    response = client.get(f"/moods/trends?from_date={DAY}&to_date={DAY}", headers=headers)

    assert response.status_code == 200
    points = response.json()["points"]
    assert len(points) == 1
    assert points[0]["average_mood"] == 6.0
    assert points[0]["entry_count"] == 2


def test_unrated_entries_are_ignored(client, auth):
    headers = auth("mood2@example.com")
    insert_entry(user_id_for("mood2@example.com"), None, _at())

    response = client.get(f"/moods/trends?from_date={DAY}&to_date={DAY}", headers=headers)

    assert response.json()["points"] == []


def test_trends_only_include_own_entries(client, auth):
    alice = auth("mood3@example.com")
    bob = auth("mood4@example.com")
    insert_entry(user_id_for("mood3@example.com"), 2, _at())
    insert_entry(user_id_for("mood4@example.com"), 10, _at())

    points = client.get(f"/moods/trends?from_date={DAY}&to_date={DAY}",
                        headers=alice).json()["points"]

    assert len(points) == 1
    assert points[0]["average_mood"] == 2.0


def test_invalid_date_range_is_rejected(client, auth):
    headers = auth("mood5@example.com")

    response = client.get("/moods/trends?from_date=2026-02-01&to_date=2026-01-01",
                          headers=headers)

    assert response.status_code == 400
