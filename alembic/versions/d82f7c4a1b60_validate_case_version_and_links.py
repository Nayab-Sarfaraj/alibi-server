"""Validate case variation versions and protect published evidence links.

Revision ID: d82f7c4a1b60
Revises: b3916f2d8a40
Create Date: 2026-11-30
"""

from collections.abc import Sequence

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "d82f7c4a1b60"
down_revision: str | Sequence[str] | None = "b3916f2d8a40"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_check_constraint(
        op.f("ck_case_variations_version_positive"),
        "case_variations",
        "version > 0",
    )
    op.execute(
        """
        CREATE FUNCTION protect_published_evidence_fact_links()
        RETURNS trigger AS $$
        DECLARE
            variation_id uuid;
            parent_status text;
        BEGIN
            IF TG_OP = 'UPDATE'
               AND NEW.case_variation_id IS DISTINCT FROM OLD.case_variation_id THEN
                RAISE EXCEPTION
                    'Evidence-fact links cannot be moved between case variations';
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
                    'Evidence-fact links are immutable after variation publication';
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
        CREATE TRIGGER protect_published_evidence_fact_links
        BEFORE INSERT OR UPDATE OR DELETE ON evidence_fact_links
        FOR EACH ROW
        EXECUTE FUNCTION protect_published_evidence_fact_links()
        """
    )


def downgrade() -> None:
    op.execute(
        "DROP TRIGGER IF EXISTS protect_published_evidence_fact_links "
        "ON evidence_fact_links"
    )
    op.execute("DROP FUNCTION IF EXISTS protect_published_evidence_fact_links()")
    op.drop_constraint(
        op.f("ck_case_variations_version_positive"),
        "case_variations",
        type_="check",
    )
