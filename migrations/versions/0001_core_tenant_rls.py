"""Core schema: tenant registry with row-level security.

Revision ID: 0001
Revises:
Create Date: 2026-12-20
"""

from alembic import op

revision: str = "0001"
down_revision: str | None = None
branch_labels: str | None = None
depends_on: str | None = None

# The rule every tenant table uses: a row is visible (USING) and writable (WITH CHECK)
# only when its tenant_id matches the tenant the app set for this transaction.
# NULLIF turns "no tenant set" into NULL, which matches no row.
TENANT_MATCH = "tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid"


def upgrade() -> None:
    # The role the app runs as. It can never skip row-level security.
    op.execute("""
        DO $$
        BEGIN
            IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'app_user') THEN
                CREATE ROLE app_user NOLOGIN NOSUPERUSER NOBYPASSRLS;
            END IF;
        END
        $$
    """)

    op.execute("CREATE SCHEMA core")
    op.execute("GRANT USAGE ON SCHEMA core TO app_user")

    op.execute("""
        CREATE TABLE core.tenant (
            tenant_id      uuid        PRIMARY KEY,
            name           text        NOT NULL,
            region         text        NOT NULL,
            status         text        NOT NULL DEFAULT 'active'
                           CHECK (status IN ('active', 'suspended', 'offboarded')),
            config_version integer     NOT NULL DEFAULT 0,
            created_at     timestamptz NOT NULL DEFAULT now()
        )
    """)
    op.execute("GRANT SELECT ON core.tenant TO app_user")

    op.execute("ALTER TABLE core.tenant ENABLE ROW LEVEL SECURITY")
    op.execute(f"""
        CREATE POLICY tenant_isolation ON core.tenant
            USING ({TENANT_MATCH})
            WITH CHECK ({TENANT_MATCH})
    """)


def downgrade() -> None:
    op.execute("DROP SCHEMA core CASCADE")
