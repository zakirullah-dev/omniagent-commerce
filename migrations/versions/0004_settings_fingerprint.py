"""Remember the fingerprint of the last settings file each shop accepted.

Revision ID: 0004
Revises: 0003
Create Date: 2026-12-28
"""

from alembic import op

revision: str = "0004"
down_revision: str | None = "0003"
branch_labels: str | None = None
depends_on: str | None = None


def upgrade() -> None:
    # config_version is already there (migration 0001). It starts at 0: nothing accepted yet.
    op.execute("ALTER TABLE core.tenant ADD COLUMN config_hash text")
    # The app may change these two columns only, never the name or the status.
    op.execute("GRANT UPDATE (config_version, config_hash) ON core.tenant TO app_user")


def downgrade() -> None:
    op.execute("REVOKE UPDATE (config_version, config_hash) ON core.tenant FROM app_user")
    op.execute("ALTER TABLE core.tenant DROP COLUMN config_hash")
