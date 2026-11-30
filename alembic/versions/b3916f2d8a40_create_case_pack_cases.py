"""Create case pack to case associations.

Revision ID: b3916f2d8a40
Revises: a27d9e4c61b3
Create Date: 2026-11-30
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "b3916f2d8a40"
down_revision: str | Sequence[str] | None = "a27d9e4c61b3"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "case_pack_cases",
        sa.Column("case_pack_id", sa.Uuid(), nullable=False),
        sa.Column("case_id", sa.Uuid(), nullable=False),
        sa.ForeignKeyConstraint(
            ["case_pack_id"],
            ["case_packs.id"],
            name=op.f("fk_case_pack_cases_case_pack_id_case_packs"),
        ),
        sa.ForeignKeyConstraint(
            ["case_id"],
            ["cases.id"],
            name=op.f("fk_case_pack_cases_case_id_cases"),
        ),
        sa.PrimaryKeyConstraint(
            "case_pack_id",
            "case_id",
            name=op.f("pk_case_pack_cases"),
        ),
    )


def downgrade() -> None:
    op.drop_table("case_pack_cases")
