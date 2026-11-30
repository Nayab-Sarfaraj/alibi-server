"""Create cases and case variations.

Revision ID: c8d2a910f54b
Revises: 709265492e07
Create Date: 2026-11-30
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "c8d2a910f54b"
down_revision: str | Sequence[str] | None = "709265492e07"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "cases",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("title", sa.String(length=100), nullable=False),
        sa.Column("slug", sa.String(length=100), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("categories", postgresql.ARRAY(sa.String()), nullable=False),
        sa.Column(
            "active",
            sa.Boolean(),
            server_default=sa.text("true"),
            nullable=False,
        ),
        sa.Column(
            "recommended_difficulty",
            sa.Enum(
                "rookie",
                "intermediate",
                "expert",
                name="recommended_difficulty",
            ),
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_cases")),
        sa.UniqueConstraint("slug", name=op.f("uq_cases_slug")),
    )
    op.create_table(
        "case_variations",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("case_id", sa.Uuid(), nullable=False),
        sa.Column("variant_key", sa.Text(), nullable=False),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column(
            "publication_status",
            sa.Enum("draft", "published", "retired", name="publication_status"),
            nullable=False,
        ),
        sa.Column(
            "player_role",
            sa.Enum("guilty", "innocent", name="player_role"),
            nullable=False,
        ),
        sa.Column("introduction", sa.Text(), nullable=False),
        sa.Column(
            "public_briefing",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
        ),
        sa.Column(
            "player_private_briefing",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
        ),
        sa.Column(
            "detective_investigation_briefing",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
        ),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("content_checksum", sa.Text(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["case_id"],
            ["cases.id"],
            name=op.f("fk_case_variations_case_id_cases"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_case_variations")),
        sa.UniqueConstraint(
            "case_id",
            "variant_key",
            "version",
            name="uq_case_variations_case_id_variant_key_version",
        ),
    )
    op.create_table(
        "canonical_facts",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("case_variation_id", sa.Uuid(), nullable=False),
        sa.Column("fact_code", sa.Text(), nullable=False),
        sa.Column("fact_type", sa.Text(), nullable=False),
        sa.Column("fact_statement", sa.Text(), nullable=False),
        sa.Column(
            "structured_details",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
        ),
        sa.Column("visibility_class", sa.Text(), nullable=False),
        sa.ForeignKeyConstraint(
            ["case_variation_id"],
            ["case_variations.id"],
            name=op.f("fk_canonical_facts_case_variation_id_case_variations"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_canonical_facts")),
        sa.UniqueConstraint(
            "case_variation_id",
            "fact_code",
            name="uq_canonical_facts_case_variation_id_fact_code",
        ),
    )
    op.execute(
        """
        CREATE FUNCTION protect_published_case_variations()
        RETURNS trigger AS $$
        BEGIN
            IF TG_OP = 'DELETE' THEN
                IF OLD.publication_status::text IN ('published', 'retired') THEN
                    RAISE EXCEPTION
                        'Published or retired case variations cannot be deleted';
                END IF;
                RETURN OLD;
            END IF;

            IF OLD.publication_status::text = 'retired'
               AND NEW.publication_status::text <> 'retired' THEN
                RAISE EXCEPTION 'Retired case variations cannot be reactivated';
            END IF;

            IF OLD.publication_status::text = 'published'
               AND NEW.publication_status::text NOT IN ('published', 'retired') THEN
                RAISE EXCEPTION
                    'Published case variations can only be retired';
            END IF;

            IF OLD.publication_status::text IS DISTINCT FROM NEW.publication_status::text
               AND NOT (
                    (OLD.publication_status::text = 'draft'
                     AND NEW.publication_status::text = 'published')
                    OR (OLD.publication_status::text = 'published'
                        AND NEW.publication_status::text = 'retired')
               ) THEN
                RAISE EXCEPTION
                    'Invalid case variation publication status transition: % -> %',
                    OLD.publication_status,
                    NEW.publication_status;
            END IF;

            IF OLD.publication_status::text IN ('published', 'retired')
               AND (
                    NEW.case_id IS DISTINCT FROM OLD.case_id
                    OR NEW.variant_key IS DISTINCT FROM OLD.variant_key
                    OR NEW.version IS DISTINCT FROM OLD.version
                    OR NEW.player_role IS DISTINCT FROM OLD.player_role
                    OR NEW.introduction IS DISTINCT FROM OLD.introduction
                    OR NEW.public_briefing IS DISTINCT FROM OLD.public_briefing
                    OR NEW.player_private_briefing IS DISTINCT FROM OLD.player_private_briefing
                    OR NEW.detective_investigation_briefing IS DISTINCT FROM OLD.detective_investigation_briefing
                    OR NEW.published_at IS DISTINCT FROM OLD.published_at
                    OR NEW.content_checksum IS DISTINCT FROM OLD.content_checksum
               ) THEN
                RAISE EXCEPTION
                    'Published or retired case variation content is immutable';
            END IF;

            RETURN NEW;
        END;
        $$ LANGUAGE plpgsql
        """
    )
    op.execute(
        """
        CREATE TRIGGER protect_published_case_variations
        BEFORE UPDATE OR DELETE ON case_variations
        FOR EACH ROW
        EXECUTE FUNCTION protect_published_case_variations()
        """
    )
    op.execute(
        """
        CREATE FUNCTION protect_published_canonical_facts()
        RETURNS trigger AS $$
        DECLARE
            variation_id uuid;
            parent_status text;
        BEGIN
            IF TG_OP = 'UPDATE'
               AND NEW.case_variation_id IS DISTINCT FROM OLD.case_variation_id THEN
                RAISE EXCEPTION
                    'Canonical facts cannot be moved between case variations';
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
                    'Canonical facts are immutable after variation publication';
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
        CREATE TRIGGER protect_published_canonical_facts
        BEFORE INSERT OR UPDATE OR DELETE ON canonical_facts
        FOR EACH ROW
        EXECUTE FUNCTION protect_published_canonical_facts()
        """
    )


def downgrade() -> None:
    op.execute(
        "DROP TRIGGER IF EXISTS protect_published_canonical_facts ON canonical_facts"
    )
    op.execute("DROP FUNCTION IF EXISTS protect_published_canonical_facts()")
    op.drop_table("canonical_facts")
    op.execute(
        "DROP TRIGGER IF EXISTS protect_published_case_variations ON case_variations"
    )
    op.execute("DROP FUNCTION IF EXISTS protect_published_case_variations()")
    op.drop_table("case_variations")
    op.drop_table("cases")
    op.execute("DROP TYPE IF EXISTS player_role")
    op.execute("DROP TYPE IF EXISTS publication_status")
    op.execute("DROP TYPE IF EXISTS recommended_difficulty")
