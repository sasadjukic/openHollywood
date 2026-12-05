"""Persist the optional field addressed by a producer revision."""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0009"
down_revision: str | None = "0008"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("human_decisions", sa.Column("revision_target", sa.JSON(), nullable=True))


def downgrade() -> None:
    op.drop_column("human_decisions", "revision_target")
