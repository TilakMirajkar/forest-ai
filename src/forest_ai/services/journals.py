from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from forest_ai.models.entry import Entry
from forest_ai.models.journal import Journal
from forest_ai.models.user import User


def open_journal(db: Session, user_id: int) -> Journal | None:
    return db.scalar(
        select(Journal)
        .where(Journal.user_id == user_id, Journal.finished_at.is_(None))
        .order_by(Journal.id.desc())
        .limit(1)
    )


def current_open_journal(db: Session, user: User) -> Journal:
    """Used when saving an entry. Creates a default book if none is open."""
    journal = open_journal(db, user.id)
    if journal is None:
        journal = Journal(user_id=user.id, name="My Journal")
        db.add(journal)
        db.flush()
    return journal


def pages_written(db: Session, journal_id: int) -> int:
    return db.scalar(
        select(func.count(Entry.id)).where(Entry.journal_id == journal_id)
    ) or 0


def mark_finished_if_full(journal: Journal, page_number: int) -> None:
    if page_number >= journal.page_limit:
        journal.finished_at = datetime.now(timezone.utc)