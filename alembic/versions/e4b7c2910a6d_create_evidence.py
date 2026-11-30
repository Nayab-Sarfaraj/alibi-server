"""Create evidence table and publication protection.

Revision ID: e4b7c2910a6d
Revises: c8d2a910f54b
Create Date: 2026-11-30
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "e4b7c2910a6d"
down_revision: str | Sequence[str] | None = "c8d2a910f54b"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "evidence",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("case_variation_id", sa.Uuid(), nullable=False),
        sa.Column("evidence_code", sa.Text(), nullable=False),
        sa.Column("evidence_type", sa.Text(), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column(
            "content_metadata",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
        ),
        sa.Column("initial_visibility", sa.Text(), nullable=False),
        sa.Column("reliability_class", sa.Text(), nullable=False),
        sa.ForeignKeyConstraint(
            ["case_variation_id"],
            ["case_variations.id"],
            name=op.f("fk_evidence_case_variation_id_case_variations"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_evidence")),
        sa.UniqueConstraint(
            "case_variation_id",
            "evidence_code",
            name="uq_evidence_case_variation_id_evidence_code",
        ),
    )
    op.execute(
        """
        CREATE FUNCTION protect_published_evidence()
        RETURNS trigger AS $$
        DECLARE
            variation_id uuid;
            parent_status text;
        BEGIN
            IF TG_OP = 'UPDATE'
               AND NEW.case_variation_id IS DISTINCT FROM OLD.case_variation_id THEN
                RAISE EXCEPTION
                    'Evidence cannot be moved between case variations';
            END IF;

            IF TG_OP = 'DELETE' THEN
                variation_id := OLD.case_variation_id;
            ELSE
                variation_id := NEW.case_variation_id;
            END IF;

            SELECT publication_status::text
            INTO parent_status
            FROM case_variations
            WHERE id = variation_id
            FOR UPDATE;

            IF parent_status IN ('published', 'retired') THEN
                RAISE EXCEPTION
                    'Evidence is immutable after variation publication';
            END IF;

            IF TG_OP = 'DELETE' THEN
                RETURN OLD;
            END IF;
            RETURN NEW;
        END;
        $$ LANGUAGE plpgsql
        """
    )
    op.execute(
        """
        CREATE TRIGGER protect_published_evidence
        BEFORE INSERT OR UPDATE OR DELETE ON evidence
        FOR EACH ROW
        EXECUTE FUNCTION protect_published_evidence()
        """
    )


def downgrade() -> None:
    op.execute("DROP TRIGGER IF EXISTS protect_published_evidence ON evidence")
    op.execute("DROP FUNCTION IF EXISTS protect_published_evidence()")
    op.drop_table("evidence")
