from datetime import date, timedelta

from sqlalchemy import Date, cast, func, select
from sqlalchemy.orm import Session

from forest_ai.models.entry import Entry

STAGES = ["Seed", "Sprout", "Sapling", "Young tree", "Mature tree"]
# Days of writing needed to reach each stage. The tree grows once per written day.
STAGE_DAYS = [0, 3, 10, 25, 60]


def health_label(health: float | None) -> str:
    if health is None:
        return "thirsty"  # no entries this week
    if health >= 0.7:
        return "thriving"
    if health >= 0.5:
        return "healthy"
    if health >= 0.35:
        return "wilting"
    return "dry"


def tree_state(db: Session, user_id: int, today: date) -> dict:
    day = cast(Entry.created_at, Date)
    days_written = db.scalar(
        select(func.count(func.distinct(day))).where(Entry.user_id == user_id)
    ) or 0
    stage_index = max(i for i, need in enumerate(STAGE_DAYS) if days_written >= need)

    week_start = today - timedelta(days=6)
    avg = db.scalar(
        select(func.avg(Entry.mood)).where(
            Entry.user_id == user_id,
            Entry.mood.is_not(None),
            day >= week_start,
            day <= today,
        )
    )
    weekly_average = round(float(avg), 2) if avg is not None else None
    health = round(weekly_average / 10, 2) if weekly_average is not None else None

    return {
        "stage": STAGES[stage_index],
        "stage_index": stage_index,
        "days_written": days_written,
        "health": health if health is not None else 0.3,
        "health_label": health_label(health),
        "weekly_average_mood": weekly_average,
    }