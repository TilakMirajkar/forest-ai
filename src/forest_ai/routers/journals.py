from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from forest_ai.db.session import get_db
from forest_ai.deps import get_current_user
from forest_ai.models.journal import Journal
from forest_ai.models.user import User
from forest_ai.schemas.journal import JournalCreate, JournalOut
from forest_ai.services.journals import open_journal, pages_written

router = APIRouter(prefix="/journals", tags=["journals"])


def _out(db: Session, journal: Journal) -> JournalOut:
    return JournalOut(
        id=journal.id,
        name=journal.name,
        page_limit=journal.page_limit,
        pages_written=pages_written(db, journal.id),
        finished=journal.finished_at is not None,
        created_at=journal.created_at,
    )


@router.post("", response_model=JournalOut, status_code=status.HTTP_201_CREATED)
def create_journal(
    payload: JournalCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if open_journal(db, user.id) is not None:
        raise HTTPException(status.HTTP_409_CONFLICT,
                            detail="Finish your current book first")
    journal = Journal(user_id=user.id, **payload.model_dump())
    db.add(journal)
    db.commit()
    db.refresh(journal)
    return _out(db, journal)


@router.get("/current", response_model=JournalOut)
def current_journal(db: Session = Depends(get_db),
                    user: User = Depends(get_current_user)):
    journal = open_journal(db, user.id)
    if journal is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="No open journal")
    return _out(db, journal)


@router.get("", response_model=list[JournalOut])
def list_journals(db: Session = Depends(get_db),
                  user: User = Depends(get_current_user)):
    rows = db.query(Journal).filter(Journal.user_id == user.id) \
             .order_by(Journal.id.desc()).all()
    return [_out(db, j) for j in rows]