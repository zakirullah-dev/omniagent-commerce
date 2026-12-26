"""Every table must have its guard: forced row-level security and a policy."""

import os

import pytest
from sqlalchemy import create_engine, text

# Tables that hold no shop data, so they need no guard. Keep this list short.
NO_GUARD_NEEDED = {"public.alembic_version"}

UNGUARDED_TABLES = text("""
    SELECT n.nspname || '.' || c.relname
    FROM pg_class c
    JOIN pg_namespace n ON n.oid = c.relnamespace
    WHERE c.relkind IN ('r', 'p')
      AND n.nspname NOT IN ('pg_catalog', 'information_schema')
      AND NOT (
          c.relrowsecurity
          AND c.relforcerowsecurity
          AND EXISTS (SELECT 1 FROM pg_policy p WHERE p.polrelid = c.oid)
      )
""")


def test_every_table_has_its_guard() -> None:
    url = os.environ.get("DATABASE_URL")
    if url is None:
        pytest.skip("DATABASE_URL is not set: start Postgres and run the migrations first")
    engine = create_engine(url)
    with engine.connect() as conn:
        unguarded = set(conn.execute(UNGUARDED_TABLES).scalars())
    engine.dispose()

    missing = sorted(unguarded - NO_GUARD_NEEDED)
    assert missing == [], f"Tables without a guard: {', '.join(missing)}"
