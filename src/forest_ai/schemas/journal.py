from datetime import datetime

from pydantic import BaseModel, Field


class JournalCreate(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    page_limit: int = Field(default=30, ge=5, le=200)


class JournalOut(BaseModel):
    id: int
    name: str
    page_limit: int
    pages_written: int
    finished: bool
    created_at: datetime