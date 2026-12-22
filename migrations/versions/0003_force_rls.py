"""Apply row-level security to the table owner too.

Revision ID: 0003
Revises: 0002
Create Date: 2026-12-22
"""

from alembic import op

revision: str = "0003"
down_revision: str | None = "0002"
branch_labels: str | None = None
depends_on: str | None = None


def upgrade() -> None:
    # Without FORCE, the user who owns the table skips its row rules.
    op.execute("ALTER TABLE core.tenant FORCE ROW LEVEL SECURITY")


def downgrade() -> None:
    op.execute("ALTER TABLE core.tenant NO FORCE ROW LEVEL SECURITY")
