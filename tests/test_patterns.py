from datetime import date, datetime

from tests.helpers import insert_entry, user_id_for

END = date(2026, 11, 25)  # Wednesday


def _at(day: date, hour: int = 12) -> datetime:
    return datetime(day.year, day.month, day.day, hour)


def test_patterns_empty_account(client, auth):
    headers = auth("pat1@example.com")

    body = client.get(f"/insights/patterns?end_date={END}", headers=headers).json()

    assert len(body["by_weekday"]) == 7
    assert body["lowest_mood_weekday"] is None
    assert body["week_over_week"]["change"] is None


def test_week_over_week_change_is_exact(client, auth):
    headers = auth("pat2@example.com")
    uid = user_id_for("pat2@example.com")
    # Current window Nov 19-25, previous Nov 12-18
    insert_entry(uid, 8, _at(date(2026, 11, 20)))
    insert_entry(uid, 6, _at(date(2026, 11, 22)))
    insert_entry(uid, 6, _at(date(2026, 11, 24)))
    insert_entry(uid, 4, _at(date(2026, 11, 14)))

    wow = client.get(f"/insights/patterns?end_date={END}",
                     headers=headers).json()["week_over_week"]

    assert wow["current_average_mood"] == 6.67
    assert wow["previous_average_mood"] == 4.0
    assert wow["change"] == 2.67


def test_lowest_weekday_is_exact(client, auth):
    headers = auth("pat3@example.com")
    uid = user_id_for("pat3@example.com")
    insert_entry(uid, 2, _at(date(2026, 11, 16)))  # Monday
    insert_entry(uid, 9, _at(date(2026, 11, 18)))  # Wednesday

    body = client.get(f"/insights/patterns?end_date={END}", headers=headers).json()

    assert body["lowest_mood_weekday"] == "Monday"
    assert body["by_weekday"][0]["average_mood"] == 2.0


def test_patterns_only_include_own_entries(client, auth):
    alice = auth("pat4@example.com")
    bob = auth("pat5@example.com")
    insert_entry(user_id_for("pat4@example.com"), 2, _at(date(2026, 11, 21)))
    insert_entry(user_id_for("pat5@example.com"), 10, _at(date(2026, 11, 21)))

    body = client.get(f"/insights/patterns?end_date={END}", headers=alice).json()

    assert body["week_over_week"]["current_average_mood"] == 2.0
