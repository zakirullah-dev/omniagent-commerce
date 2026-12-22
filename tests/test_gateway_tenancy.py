"""The gateway reads only the shop named in the X-Tenant-Id header."""

import os
import uuid
from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text

from gateway.db import get_engine
from gateway.main import app

SHOP_A = uuid.UUID("00000000-0000-0000-0000-0000000000a1")
SHOP_B = uuid.UUID("00000000-0000-0000-0000-0000000000b1")


@pytest.fixture
def client() -> Iterator[TestClient]:
    url = os.environ.get("DATABASE_URL")
    if url is None or "APP_DATABASE_URL" not in os.environ:
        pytest.skip("Database URLs are not set: start Postgres and run the migrations first")
    engine = create_engine(url)
    # Add two shops as the admin user, who is not stopped by row-level security.
    with engine.begin() as conn:
        conn.execute(
            text(
                "INSERT INTO core.tenant (tenant_id, name, region) "
                "VALUES (:a, 'Gateway Shop A', 'local'), (:b, 'Gateway Shop B', 'local') "
                "ON CONFLICT (tenant_id) DO NOTHING"
            ),
            {"a": SHOP_A, "b": SHOP_B},
        )
    yield TestClient(app)
    with engine.begin() as conn:
        conn.execute(
            text("DELETE FROM core.tenant WHERE tenant_id IN (:a, :b)"),
            {"a": SHOP_A, "b": SHOP_B},
        )
    engine.dispose()


def test_shop_a_gets_its_own_row(client: TestClient) -> None:
    response = client.get("/tenant", headers={"X-Tenant-Id": str(SHOP_A)})
    assert response.status_code == 200
    assert response.json()["name"] == "Gateway Shop A"


def test_shop_b_gets_its_own_row(client: TestClient) -> None:
    response = client.get("/tenant", headers={"X-Tenant-Id": str(SHOP_B)})
    assert response.status_code == 200
    assert response.json()["name"] == "Gateway Shop B"


def test_unknown_shop_sees_nothing(client: TestClient) -> None:
    response = client.get("/tenant", headers={"X-Tenant-Id": str(uuid.uuid4())})
    assert response.status_code == 404


def test_request_without_tenant_is_rejected(client: TestClient) -> None:
    response = client.get("/tenant")
    assert response.status_code == 422


def test_bad_tenant_id_is_rejected(client: TestClient) -> None:
    response = client.get("/tenant", headers={"X-Tenant-Id": "not-a-uuid"})
    assert response.status_code == 422


def test_reused_connection_forgets_the_last_shop(client: TestClient) -> None:
    with get_engine().begin() as conn:
        first_pid = conn.execute(text("SELECT pg_backend_pid()")).scalar_one()

    response = client.get("/tenant", headers={"X-Tenant-Id": str(SHOP_A)})
    assert response.json()["name"] == "Gateway Shop A"

    # Borrow the connection again, this time without naming a shop.
    with get_engine().begin() as conn:
        second_pid = conn.execute(text("SELECT pg_backend_pid()")).scalar_one()
        rows = conn.execute(text("SELECT tenant_id FROM core.tenant")).all()

    assert second_pid == first_pid  # the same connection really was reused
    assert rows == []
