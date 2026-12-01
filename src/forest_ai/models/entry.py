# src/forest_ai/models/entry.py
from datetime import datetime

from pgvector.sqlalchemy import Vector
from sqlalchemy import ForeignKey, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from forest_ai.db.base import Base


class Entry(Base):
    __tablename__ = "entries"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    content: Mapped[str] = mapped_column(Text)
    # AI-inferred mood (1-10). Never accepted from the client.
    mood: Mapped[int | None] = mapped_column(Integer, nullable=True)
    # Full AI analysis of the entry (emotions, topics, summary, suggestions).
    analysis: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    # pending | done | failed
    analysis_status: Mapped[str] = mapped_column(
        String(16), default="pending", server_default="pending"
    )
    journal_id: Mapped[int | None] = mapped_column(
        ForeignKey("journals.id", ondelete="CASCADE"), index=True, nullable=True
    )
    page_number: Mapped[int | None] = mapped_column(Integer, nullable=True)
    embedding: Mapped[list[float] | None] = mapped_column(Vector(768), nullable=True)
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        server_default=func.now(), onupdate=func.now()
    )
