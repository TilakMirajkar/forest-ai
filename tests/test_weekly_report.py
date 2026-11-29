from datetime import date, datetime
from types import SimpleNamespace

from sqlalchemy import text

from forest_ai.db.session import engine
from forest_ai.services.analysis import AnalysisError
from forest_ai.services.weekly_report import build_stats
from tests.helpers import insert_entry, user_id_for

END = date(2026, 11, 25)  # Wednesday. Current week: Nov 19-25, previous: Nov 12-18.


def _at(day: date, hour: int = 12) -> datetime:
    return datetime(day.year, day.month, day.day, hour)


def _fake(day: date, mood: int, topics=(), emotions=(), change=(), keep=()):
    return SimpleNamespace(
        created_at=_at(day), mood=mood,
        analysis={"topics": list(topics), "emotions": list(emotions),
                  "what_to_change": list(change), "what_to_keep": list(keep)},
    )


def test_build_stats_is_pure_math():
    current = [
        _fake(date(2026, 11, 20), 8, topics=["work"], emotions=["calm"], keep=["walk"]),
        _fake(date(2026, 11, 22), 6, topics=["work", "sleep"], change=["sleep earlier"]),
        _fake(date(2026, 11, 24), 4, topics=["family"], emotions=["calm"]),
    ]
    previous = [_fake(date(2026, 11, 14), 4)]

    stats = build_stats(current, date(2026, 11, 19), END, previous)

    assert stats["entry_count"] == 3
    assert stats["active_days"] == 3
    assert stats["average_mood"] == 6.0
    assert stats["previous_week_average_mood"] == 4.0
    assert stats["change_vs_previous_week"] == 2.0
    assert stats["best_day"] == {"day": "2026-11-20", "average_mood": 8.0}
    assert stats["hardest_day"] == {"day": "2026-11-24", "average_mood": 4.0}
    assert stats["top_topics"][0] == "work"
    assert stats["top_emotions"][0] == "calm"
    assert stats["suggestions_to_change"] == ["sleep earlier"]
    assert stats["things_to_keep"] == ["walk"]


def test_build_stats_empty_week():
    stats = build_stats([], date(2026, 11, 19), END, [])

    assert stats["entry_count"] == 0
    assert stats["average_mood"] is None
    assert stats["change_vs_previous_week"] is None
    assert stats["best_day"] is None


def test_endpoint_returns_stats_and_narrative(client, auth):
    headers = auth("wk1@example.com")
    uid = user_id_for("wk1@example.com")
    insert_entry(uid, 8, _at(date(2026, 11, 20)), analysis={"topics": ["work"]})
    insert_entry(uid, 6, _at(date(2026, 11, 22)))
    insert_entry(uid, 4, _at(date(2026, 11, 14)))  # previous week

    body = client.get(f"/insights/weekly-report?end_date={END.isoformat()}",
                      headers=headers).json()

    assert body["stats"]["average_mood"] == 7.0
    assert body["stats"]["previous_week_average_mood"] == 4.0
    assert body["stats"]["change_vs_previous_week"] == 3.0
    assert body["stats"]["top_topics"] == ["work"]
    assert body["narrative"] == "A test weekly reflection."


def test_endpoint_still_returns_stats_when_model_down(client, auth, monkeypatch):
    def _down(stats):
        raise AnalysisError("Local model is unavailable")

    monkeypatch.setattr("forest_ai.routers.insights.write_weekly_narrative", _down)
    headers = auth("wk2@example.com")
    uid = user_id_for("wk2@example.com")
    insert_entry(uid, 5, _at(date(2026, 11, 21)))

    body = client.get(f"/insights/weekly-report?end_date={END.isoformat()}",
                      headers=headers).json()

    assert body["stats"]["entry_count"] == 1
    assert body["narrative"] is None


def test_unanalysed_entries_are_not_counted(client, auth):
    headers = auth("wk3@example.com")
    uid = user_id_for("wk3@example.com")
    insert_entry(uid, 7, _at(date(2026, 11, 21)))
    with engine.begin() as conn:
        conn.execute(text(
            "INSERT INTO entries (user_id, content, created_at, updated_at, analysis_status) "
            "VALUES (:u, 'failed one', :t, :t, 'failed')"), {"u": uid, "t": _at(date(2026, 11, 22))})

    body = client.get(f"/insights/weekly-report?end_date={END.isoformat()}",
                      headers=headers).json()

    assert body["stats"]["entry_count"] == 1
    assert body["stats"]["average_mood"] == 7.0


def test_weekly_report_only_includes_own_entries(client, auth):
    alice = auth("wk4@example.com")
    bob = auth("wk5@example.com")
    insert_entry(user_id_for("wk4@example.com"), 2, _at(date(2026, 11, 21)))
    insert_entry(user_id_for("wk5@example.com"), 10, _at(date(2026, 11, 21)))

    body = client.get(f"/insights/weekly-report?end_date={END.isoformat()}",
                      headers=alice).json()

    assert body["stats"]["average_mood"] == 2.0
