from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from forest_ai.db.session import get_db
from forest_ai.deps import get_current_user
from forest_ai.models.user import User
from forest_ai.services.tree import tree_state

router = APIRouter(prefix="/tree", tags=["tree"])


@router.get("")
def get_tree(
    end_date: date | None = Query(default=None),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return tree_state(db, user.id, end_date or date.today())