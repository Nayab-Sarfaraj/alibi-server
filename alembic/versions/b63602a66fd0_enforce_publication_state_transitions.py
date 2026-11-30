"""enforce publication state transitions

Revision ID: b63602a66fd0
Revises: f1c8b3a6d950
Create Date: 2026-11-30 16:23:23.796635

"""

from collections.abc import Sequence

# revision identifiers, used by Alembic.
revision: str = "b63602a66fd0"
down_revision: str | Sequence[str] | None = "f1c8b3a6d950"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
