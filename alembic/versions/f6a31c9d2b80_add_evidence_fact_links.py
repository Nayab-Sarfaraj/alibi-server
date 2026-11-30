"""Add evidence-to-fact relationships.

Revision ID: f6a31c9d2b80
Revises: e4b7c2910a6d
Create Date: 2026-11-30
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "f6a31c9d2b80"
down_revision: str | Sequence[str] | None = "e4b7c2910a6d"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_unique_constraint(
        "uq_evidence_case_variation_id_id",
        "evidence",
        ["case_variation_id", "id"],
    )
    op.create_unique_constraint(
        "uq_canonical_facts_case_variation_id_id",
        "canonical_facts",
        ["case_variation_id", "id"],
    )
    op.create_table(
        "evidence_fact_links",
        sa.Column("case_variation_id", sa.Uuid(), nullable=False),
        sa.Column("evidence_id", sa.Uuid(), nullable=False),
        sa.Column("fact_id", sa.Uuid(), nullable=False),
        sa.Column("relation_type", sa.Text(), nullable=False),
        sa.CheckConstraint(
            "relation_type IN ('SUPPORTS', 'CONTRADICTS', 'CONTEXT')",
            name=op.f("ck_evidence_fact_links_relation_type"),
        ),
        sa.ForeignKeyConstraint(
            ["case_variation_id"],
            ["case_variations.id"],
            name=op.f("fk_evidence_fact_links_case_variation_id_case_variations"),
        ),
        sa.ForeignKeyConstraint(
            ["case_variation_id", "evidence_id"],
            ["evidence.case_variation_id", "evidence.id"],
            name="fk_evidence_fact_links_evidence_same_variation",
        ),
        sa.ForeignKeyConstraint(
            ["case_variation_id", "fact_id"],
            ["canonical_facts.case_variation_id", "canonical_facts.id"],
            name="fk_evidence_fact_links_fact_same_variation",
        ),
        sa.PrimaryKeyConstraint(
            "case_variation_id",
            "evidence_id",
            "fact_id",
            name=op.f("pk_evidence_fact_links"),
        ),
    )


def downgrade() -> None:
    op.drop_table("evidence_fact_links")
    op.drop_constraint(
        "uq_canonical_facts_case_variation_id_id",
        "canonical_facts",
        type_="unique",
    )
    op.drop_constraint(
        "uq_evidence_case_variation_id_id",
        "evidence",
        type_="unique",
    )
