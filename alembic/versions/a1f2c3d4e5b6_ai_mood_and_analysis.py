"""AI-inferred mood and entry analysis; user-entered mood removed

Revision ID: a1f2c3d4e5b6
Revises: 356969ff7b72
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "a1f2c3d4e5b6"
down_revision = "356969ff7b72"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Old mood values were typed by the user. Clear them so the AI can re-infer.
    op.execute("UPDATE entries SET mood = NULL")
    op.add_column("entries", sa.Column("analysis", postgresql.JSONB(), nullable=True))
    op.add_column("entries", sa.Column("analysis_status", sa.String(16),
                                       nullable=False, server_default="pending"))


def downgrade() -> None:
    op.drop_column("entries", "analysis_status")
    op.drop_column("entries", "analysis")
