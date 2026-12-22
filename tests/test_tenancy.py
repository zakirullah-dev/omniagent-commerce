"""Isolation probes for core.tenant: each shop sees only its own row."""

import os
import uuid
from collections.abc import Iterator

import pytest
from sqlalchemy import Engine, create_engine, text
from sqlalchemy.exc import ProgrammingError

SHOP_A = uuid.UUID("00000000-0000-0000-0000-00000000000a")
SHOP_B = uuid.UUID("00000000-0000-0000-0000-00000000000b")


@pytest.fixture
def engine() -> Iterator[Engine]:
    url = os.environ.get("DATABASE_URL")
    if url is None:
        pytest.skip("DATABASE_URL is not set: start Postgres and run the migrations first")
    engine = create_engine(url)
    # Set up as the admin user, who is not stopped by row-level security.
    with engine.begin() as conn:
        conn.execute(
            text(
                "INSERT INTO core.tenant (tenant_id, name, region) "
                "VALUES (:a, 'Shop A', 'local'), (:b, 'Shop B', 'local') "
                "ON CONFLICT (tenant_id) DO NOTHING"
            ),
            {"a": SHOP_A, "b": SHOP_B},
        )
    yield engine
    with engine.begin() as conn:
        conn.execute(
            text("DELETE FROM core.tenant WHERE tenant_id IN (:a, :b)"),
            {"a": SHOP_A, "b": SHOP_B},
        )
    engine.dispose()


def visible_tenants(engine: Engine, tenant_id: uuid.UUID | None) -> set[uuid.UUID]:
    """Read core.tenant the way the app will: as app_user, inside one transaction."""
    with engine.begin() as conn:
        conn.execute(text("SET LOCAL ROLE app_user"))
        if tenant_id is not None:
            conn.execute(
                text("SELECT set_config('app.tenant_id', :tenant_id, true)"),
                {"tenant_id": str(tenant_id)},
            )
        return set(conn.execute(text("SELECT tenant_id FROM core.tenant")).scalars())


def test_shop_a_sees_only_itself(engine: Engine) -> None:
    assert visible_tenants(engine, SHOP_A) == {SHOP_A}


def test_shop_b_sees_only_itself(engine: Engine) -> None:
    assert visible_tenants(engine, SHOP_B) == {SHOP_B}


def test_no_tenant_set_sees_nothing(engine: Engine) -> None:
    assert visible_tenants(engine, None) == set()


def test_app_cannot_add_tenants(engine: Engine) -> None:
    with pytest.raises(ProgrammingError, match="permission denied"):
        with engine.begin() as conn:
            conn.execute(text("SET LOCAL ROLE app_user"))
            conn.execute(
                text("INSERT INTO core.tenant (tenant_id, name, region) VALUES (:id, 'X', 'x')"),
                {"id": uuid.uuid4()},
            )


def test_table_owner_sees_nothing_without_a_tenant(engine: Engine) -> None:
    with engine.connect() as conn:
        # Lend the table to an ordinary owner, because a superuser skips every row rule.
        conn.execute(text("CREATE ROLE probe_owner"))
        conn.execute(text("GRANT USAGE ON SCHEMA core TO probe_owner"))
        conn.execute(text("ALTER TABLE core.tenant OWNER TO probe_owner"))
        conn.execute(text("SET LOCAL ROLE probe_owner"))
        rows = conn.execute(text("SELECT tenant_id FROM core.tenant")).all()
        # Undo everything above: the role, the grant and the new owner.
        conn.rollback()
    assert rows == []
