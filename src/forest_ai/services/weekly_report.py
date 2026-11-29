# src/forest_ai/services/weekly_report.py
"""Builds the weekly report from AI-inferred mood and analysis data."""
from collections import Counter
from datetime import date, timedelta

from sqlalchemy import Date, cast, select
from sqlalchemy.orm import Session

from forest_ai.models.entry import Entry


def _entries_between(db: Session, user_id: int, start: date, end: date) -> list[Entry]:
    day = cast(Entry.created_at, Date)
    stmt = (
        select(Entry)
        .where(Entry.user_id == user_id, day >= start, day <= end,
               Entry.mood.is_not(None))
        .order_by(Entry.created_at)
    )
    return list(db.scalars(stmt).all())


def _average(values: list[int]) -> float | None:
    return round(sum(values) / len(values), 2) if values else None


def build_stats(entries: list[Entry], start: date, end: date,
                previous: list[Entry]) -> dict:
    """Pure function: all numbers come from here, never from the model."""
    by_day: dict[date, list[int]] = {}
    for e in entries:
        by_day.setdefault(e.created_at.date(), []).append(e.mood)
    daily = {d: _average(v) for d, v in sorted(by_day.items())}

    ranked = sorted(daily.items(), key=lambda kv: kv[1])
    hardest = {"day": ranked[0][0].isoformat(), "average_mood": ranked[0][1]} if ranked else None
    best = {"day": ranked[-1][0].isoformat(), "average_mood": ranked[-1][1]} if ranked else None

    current_avg = _average([e.mood for e in entries])
    previous_avg = _average([e.mood for e in previous])
    change = (round(current_avg - previous_avg, 2)
              if current_avg is not None and previous_avg is not None else None)

    topics, emotions = Counter(), Counter()
    for e in entries:
        analysis = e.analysis or {}
        topics.update(analysis.get("topics", []))
        emotions.update(analysis.get("emotions", []))

    return {
        "from_date": start.isoformat(),
        "to_date": end.isoformat(),
        "entry_count": len(entries),
        "active_days": len(by_day),
        "average_mood": current_avg,
        "previous_week_average_mood": previous_avg,
        "change_vs_previous_week": change,
        "daily_average_mood": {d.isoformat(): v for d, v in daily.items()},
        "best_day": best,
        "hardest_day": hardest,
        "top_topics": [t for t, _ in topics.most_common(5)],
        "top_emotions": [t for t, _ in emotions.most_common(5)],
        "suggestions_to_change": [s for e in entries
                                  for s in (e.analysis or {}).get("what_to_change", [])][:8],
        "things_to_keep": [s for e in entries
                           for s in (e.analysis or {}).get("what_to_keep", [])][:8],
    }


def weekly_inputs(db: Session, user_id: int, end: date) -> tuple[date, date, list[Entry], list[Entry]]:
    start = end - timedelta(days=6)
    previous_start = start - timedelta(days=7)
    current = _entries_between(db, user_id, start, end)
    previous = _entries_between(db, user_id, previous_start, start - timedelta(days=1))
    return start, end, current, previous
