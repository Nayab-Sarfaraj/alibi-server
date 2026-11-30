"""Create case packs table.

Revision ID: a27d9e4c61b3
Revises: f6a31c9d2b80
Create Date: 2026-11-30
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "a27d9e4c61b3"
down_revision: str | Sequence[str] | None = "f6a31c9d2b80"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "case_packs",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("code", sa.Text(), nullable=False),
        sa.Column("title", sa.Text(), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column(
            "active",
            sa.Boolean(),
            server_default=sa.text("true"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_case_packs")),
        sa.UniqueConstraint("code", name=op.f("uq_case_packs_code")),
    )


def downgrade() -> None:
    op.drop_table("case_packs")
