"""add ai fields to exercise session

Revision ID: 6bf3bef024e5
Revises: fc34583ad455
Create Date: 2026-07-21 01:58:53.454976

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "6bf3bef024e5"
down_revision: Union[str, Sequence[str], None] = "fc34583ad455"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""

    # Add nullable column
    op.add_column(
        "exercise_sessions",
        sa.Column("video_path", sa.String(length=500), nullable=True),
    )

    # Add NOT NULL column with default for existing records
    op.add_column(
        "exercise_sessions",
        sa.Column(
            "analysis_status",
            sa.String(length=20),
            nullable=False,
            server_default="Pending",
        ),
    )

    # Remove database default after existing rows are updated
    op.alter_column(
        "exercise_sessions",
        "analysis_status",
        server_default=None,
    )

    # Add nullable columns
    op.add_column(
        "exercise_sessions",
        sa.Column("feedback", sa.String(length=1000), nullable=True),
    )

    op.add_column(
        "exercise_sessions",
        sa.Column("analyzed_at", sa.DateTime(), nullable=True),
    )


def downgrade() -> None:
    """Downgrade schema."""

    op.drop_column("exercise_sessions", "analyzed_at")
    op.drop_column("exercise_sessions", "feedback")
    op.drop_column("exercise_sessions", "analysis_status")
    op.drop_column("exercise_sessions", "video_path")