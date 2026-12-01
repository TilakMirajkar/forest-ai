"""Add journals and page numbers to entries

Revision ID: b2c3d4e5f6a7
Revises: a1f2c3d4e5b6
"""
import sqlalchemy as sa
from alembic import op

revision = "b2c3d4e5f6a7"
down_revision = "a1f2c3d4e5b6"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "journals",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(),
                  sa.ForeignKey("users.id", ondelete="CASCADE"),
                  nullable=False, index=True),
        sa.Column("name", sa.String(80), nullable=False),
        sa.Column("page_limit", sa.Integer(), nullable=False, server_default="30"),
        sa.Column("finished_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True),
                  server_default=sa.func.now(), nullable=False),
    )
    op.add_column("entries", sa.Column(
        "journal_id", sa.Integer(),
        sa.ForeignKey("journals.id", ondelete="CASCADE"),
        nullable=True, index=True))
    op.add_column("entries", sa.Column("page_number", sa.Integer(), nullable=True))


def downgrade() -> None:
    op.drop_column("entries", "page_number")
    op.drop_column("entries", "journal_id")
    op.drop_table("journals")