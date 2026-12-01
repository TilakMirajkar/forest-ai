from datetime import datetime

from pydantic import BaseModel, Field


class EntryCreate(BaseModel):
    # The user only writes. Mood is inferred by the AI.
    content: str = Field(min_length=1, max_length=10_000)


class EntryUpdate(BaseModel):
    content: str | None = Field(default=None, min_length=1, max_length=10_000)


class EntryAnalysisOut(BaseModel):
    mood_score: int
    mood_label: str
    emotions: list[str]
    topics: list[str]
    summary: str
    what_to_change: list[str]
    what_to_keep: list[str]


class EntryOut(BaseModel):
    id: int
    content: str
    mood: int | None
    analysis: EntryAnalysisOut | None
    analysis_status: str
    page_number: int | None = None
    journal_id: int | None = None
    created_at: datetime
    updated_at: datetime
    model_config = {"from_attributes": True}
