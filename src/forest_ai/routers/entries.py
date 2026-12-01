from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from forest_ai.db.session import get_db
from forest_ai.deps import get_current_user
from forest_ai.models.entry import Entry
from forest_ai.models.user import User
from forest_ai.schemas.entry import EntryCreate, EntryOut, EntryUpdate
from forest_ai.services.analysis import AnalysisError, analyze_entry
from forest_ai.services.embeddings import try_embed
from forest_ai.services.journals import (current_open_journal,
                                         mark_finished_if_full, pages_written)

router = APIRouter(prefix="/entries", tags=["entries"])


def _apply_analysis(entry: Entry) -> None:
    """Ask the local model for mood and insight. A failure never blocks saving."""
    try:
        result = analyze_entry(entry.content)
    except AnalysisError:
        entry.analysis_status = "failed"
        return
    entry.mood = result.mood_score
    entry.analysis = result.model_dump()
    entry.analysis_status = "done"


def _get_owned_entry(entry_id: int, db: Session, user: User) -> Entry:
    """Fetch an entry only if it belongs to the user. Otherwise 404."""
    entry = db.scalar(
        select(Entry).where(Entry.id == entry_id, Entry.user_id == user.id)
    )
    if entry is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Entry not found")
    return entry


@router.post("", response_model=EntryOut, status_code=status.HTTP_201_CREATED)
def create_entry(
    payload: EntryCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    journal = current_open_journal(db, user)
    page = pages_written(db, journal.id) + 1

    entry = Entry(user_id=user.id, content=payload.content,
                  journal_id=journal.id, page_number=page)
    entry.embedding = try_embed(payload.content)
    _apply_analysis(entry)
    db.add(entry)
    mark_finished_if_full(journal, page)
    db.commit()
    db.refresh(entry)
    return entry


@router.get("", response_model=list[EntryOut])
def list_entries(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    stmt = (
        select(Entry)
        .where(Entry.user_id == user.id)
        .order_by(Entry.created_at.desc(), Entry.id.desc())
        .limit(limit)
        .offset(offset)
    )
    return db.scalars(stmt).all()


@router.get("/{entry_id}", response_model=EntryOut)
def get_entry(
    entry_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return _get_owned_entry(entry_id, db, user)


@router.patch("/{entry_id}", response_model=EntryOut)
def update_entry(
    entry_id: int,
    payload: EntryUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    entry = _get_owned_entry(entry_id, db, user)
    # exclude_unset: only change fields the client actually sent
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(entry, field, value)

    if payload.content is not None:
        entry.embedding = try_embed(payload.content)
        _apply_analysis(entry)
    
    db.commit()
    db.refresh(entry)
    return entry


@router.delete("/{entry_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_entry(
    entry_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    entry = _get_owned_entry(entry_id, db, user)
    db.delete(entry)
    db.commit()