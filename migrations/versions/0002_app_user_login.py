"""Let the app log in as app_user, the role row-level security always applies to.

Revision ID: 0002
Revises: 0001
Create Date: 2026-12-22
"""

import os

from alembic import op

revision: str = "0002"
down_revision: str | None = "0001"
branch_labels: str | None = None
depends_on: str | None = None


def upgrade() -> None:
    # The password comes from the environment, never from git.
    password = os.environ["APP_DB_PASSWORD"]
    # ALTER ROLE cannot take a placeholder, so quote it the SQL way: ' becomes ''.
    quoted = "'" + password.replace("'", "''") + "'"
    op.execute(f"ALTER ROLE app_user LOGIN PASSWORD {quoted}")


def downgrade() -> None:
    op.execute("ALTER ROLE app_user NOLOGIN PASSWORD NULL")
