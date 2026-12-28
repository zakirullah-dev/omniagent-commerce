"""Three ways to walk past row-level security, and a test that closes each one."""

import os
from collections.abc import Iterator

import pytest
from sqlalchemy import Connection, create_engine, text

# app_user itself, or any role it can switch to, that skips every row rule.
ADMIN_POWERS = text("""
    SELECT rolname
    FROM pg_roles
    WHERE (rolsuper OR rolbypassrls)
      AND pg_has_role('app_user', oid, 'MEMBER')
""")

# Saved copies (materialized views) that a person has checked and allowed, by full name.
APPROVED_COPIES: set[str] = set()

SAVED_COPIES = text("""
    SELECT n.nspname || '.' || c.relname
    FROM pg_class c
    JOIN pg_namespace n ON n.oid = c.relnamespace
    WHERE c.relkind = 'm'
""")

# Views that read with their owner's rights instead of the caller's.
OWNER_RIGHTS_VIEWS = text("""
    SELECT n.nspname || '.' || c.relname
    FROM pg_class c
    JOIN pg_namespace n ON n.oid = c.relnamespace
    WHERE c.relkind = 'v'
      AND n.nspname NOT IN ('pg_catalog', 'information_schema')
      AND NOT 'security_invoker=true' = ANY (coalesce(c.reloptions, '{}'))
""")


@pytest.fixture
def conn() -> Iterator[Connection]:
    url = os.environ.get("DATABASE_URL")
    if url is None:
        pytest.skip("DATABASE_URL is not set: start Postgres and run the migrations first")
    engine = create_engine(url)
    with engine.connect() as connection:
        yield connection
    engine.dispose()


def test_app_user_has_no_admin_powers(conn: Connection) -> None:
    powerful = sorted(conn.execute(ADMIN_POWERS).scalars())
    assert powerful == [], f"app_user can skip every guard through: {', '.join(powerful)}"


def test_every_saved_copy_is_approved(conn: Connection) -> None:
    unapproved = sorted(set(conn.execute(SAVED_COPIES).scalars()) - APPROVED_COPIES)
    assert unapproved == [], f"Saved copies nobody approved: {', '.join(unapproved)}"


def test_every_view_uses_the_callers_rights(conn: Connection) -> None:
    unsafe = sorted(conn.execute(OWNER_RIGHTS_VIEWS).scalars())
    assert unsafe == [], f"Views that read with their owner's rights: {', '.join(unsafe)}"
