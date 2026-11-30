"""Add enums for facts and evidence visibility.

Revision ID: f1c8b3a6d950
Revises: d82f7c4a1b60
Create Date: 2026-11-30
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "f1c8b3a6d950"
down_revision: str | Sequence[str] | None = "d82f7c4a1b60"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


FACT_TYPES = (
    "PERSON",
    "LOCATION",
    "EVENT",
    "ACTION",
    "MOTIVE",
    "RELATIONSHIP",
    "OBJECT",
    "CIRCUMSTANCE",
)
VISIBILITY_CLASSES = (
    "CANONICAL_ONLY",
    "DETECTIVE_ONLY",
    "PLAYER_ONLY",
    "SHARED",
)
INITIAL_VISIBILITIES = (
    "HIDDEN",
    "DETECTIVE_ONLY",
    "PLAYER_ONLY",
    "SHARED",
)
RELIABILITY_CLASSES = (
    "VERIFIED",
    "RELIABLE",
    "UNCERTAIN",
    "UNRELIABLE",
)


def upgrade() -> None:
    op.execute(
        "CREATE TYPE case_fact_type AS ENUM "
        "('PERSON', 'LOCATION', 'EVENT', 'ACTION', 'MOTIVE', "
        "'RELATIONSHIP', 'OBJECT', 'CIRCUMSTANCE')"
    )
    op.execute(
        "CREATE TYPE case_visibility_class AS ENUM "
        "('CANONICAL_ONLY', 'DETECTIVE_ONLY', 'PLAYER_ONLY', 'SHARED')"
    )
    op.execute(
        "CREATE TYPE case_initial_visibility AS ENUM "
        "('HIDDEN', 'DETECTIVE_ONLY', 'PLAYER_ONLY', 'SHARED')"
    )
    op.execute(
        "CREATE TYPE case_reliability_class AS ENUM "
        "('VERIFIED', 'RELIABLE', 'UNCERTAIN', 'UNRELIABLE')"
    )

    op.alter_column(
        "canonical_facts",
        "fact_type",
        existing_type=sa.Text(),
        type_=postgresql.ENUM(*FACT_TYPES, name="case_fact_type", create_type=False),
        postgresql_using="upper(fact_type)::case_fact_type",
        existing_nullable=False,
    )
    op.alter_column(
        "canonical_facts",
        "visibility_class",
        existing_type=sa.Text(),
        type_=postgresql.ENUM(
            *VISIBILITY_CLASSES,
            name="case_visibility_class",
            create_type=False,
        ),
        postgresql_using="upper(visibility_class)::case_visibility_class",
        existing_nullable=False,
    )
    op.alter_column(
        "evidence",
        "initial_visibility",
        existing_type=sa.Text(),
        type_=postgresql.ENUM(
            *INITIAL_VISIBILITIES,
            name="case_initial_visibility",
            create_type=False,
        ),
        postgresql_using="upper(initial_visibility)::case_initial_visibility",
        existing_nullable=False,
    )
    op.alter_column(
        "evidence",
        "reliability_class",
        existing_type=sa.Text(),
        type_=postgresql.ENUM(
            *RELIABILITY_CLASSES,
            name="case_reliability_class",
            create_type=False,
        ),
        postgresql_using="upper(reliability_class)::case_reliability_class",
        existing_nullable=False,
    )


def downgrade() -> None:
    op.alter_column(
        "evidence",
        "reliability_class",
        existing_type=postgresql.ENUM(
            *RELIABILITY_CLASSES,
            name="case_reliability_class",
            create_type=False,
        ),
        type_=sa.Text(),
        postgresql_using="reliability_class::text",
        existing_nullable=False,
    )
    op.alter_column(
        "evidence",
        "initial_visibility",
        existing_type=postgresql.ENUM(
            *INITIAL_VISIBILITIES,
            name="case_initial_visibility",
            create_type=False,
        ),
        type_=sa.Text(),
        postgresql_using="initial_visibility::text",
        existing_nullable=False,
    )
    op.alter_column(
        "canonical_facts",
        "visibility_class",
        existing_type=postgresql.ENUM(
            *VISIBILITY_CLASSES,
            name="case_visibility_class",
            create_type=False,
        ),
        type_=sa.Text(),
        postgresql_using="visibility_class::text",
        existing_nullable=False,
    )
    op.alter_column(
        "canonical_facts",
        "fact_type",
        existing_type=postgresql.ENUM(
            *FACT_TYPES, name="case_fact_type", create_type=False
        ),
        type_=sa.Text(),
        postgresql_using="fact_type::text",
        existing_nullable=False,
    )
    op.execute("DROP TYPE case_reliability_class")
    op.execute("DROP TYPE case_initial_visibility")
    op.execute("DROP TYPE case_visibility_class")
    op.execute("DROP TYPE case_fact_type")
