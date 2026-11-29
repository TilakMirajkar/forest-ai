from datetime import date, datetime

from tests.helpers import insert_entry, user_id_for

END = "2020-01-07"


def _at(day: date, hour: int = 12) -> datetime:
    return datetime(day.year, day.month, day.day, hour)


def test_summary_with_no_entries(client, auth):
    headers = auth("ins1@example.com")

    body = client.get(f"/insights/summary?end_date={END}", headers=headers).json()

    assert body["entry_count"] == 0
    assert body["active_days"] == 0
    assert body["average_mood"] is None
    assert body["best_day"] is None
    assert body["hardest_day"] is None


def test_summary_counts_and_averages(client, auth):
    headers = auth("ins2@example.com")
    uid = user_id_for("ins2@example.com")
    day = date(2020, 1, 6)
    insert_entry(uid, 4, _at(day, 9))
    insert_entry(uid, 8, _at(day, 18))
    insert_entry(uid, None, _at(day, 20))  # not analysed: not rated

    body = client.get(f"/insights/summary?end_date={END}", headers=headers).json()

    assert body["entry_count"] == 3
    assert body["active_days"] == 1
    assert body["average_mood"] == 6.0
    assert body["best_day"]["average_mood"] == 6.0
    assert body["hardest_day"]["average_mood"] == 6.0


def test_summary_ignores_entries_outside_range(client, auth):
    headers = auth("ins3@example.com")
    insert_entry(user_id_for("ins3@example.com"), 7, _at(date(2026, 11, 20)))

    body = client.get(f"/insights/summary?end_date={END}", headers=headers).json()

    assert body["entry_count"] == 0
    assert body["from_date"] == "2020-01-01"
    assert body["to_date"] == END


def test_summary_only_includes_own_entries(client, auth):
    alice = auth("ins4@example.com")
    bob = auth("ins5@example.com")
    insert_entry(user_id_for("ins4@example.com"), 3, _at(date(2020, 1, 5)))
    insert_entry(user_id_for("ins5@example.com"), 9, _at(date(2020, 1, 5)))

    body = client.get(f"/insights/summary?end_date={END}", headers=alice).json()

    assert body["entry_count"] == 1
    assert body["average_mood"] == 3.0
