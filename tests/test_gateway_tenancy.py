"""The gateway reads only the shop named in the caller's signed pass."""

import os
import uuid
from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text

from gateway.db import get_engine
from gateway.main import app
from security.passes import Caller, make_pass
from security.signing import generate_keys

SHOP_A = uuid.UUID("00000000-0000-0000-0000-0000000000a1")
SHOP_B = uuid.UUID("00000000-0000-0000-0000-0000000000b1")
PRIVATE_KEY, PUBLIC_KEY = generate_keys()


def show_pass(shop: uuid.UUID) -> dict[str, str]:
    """The header a caller from this shop sends with a genuine pass."""
    token = make_pass(Caller(tenant_id=shop, subject="sara"), PRIVATE_KEY)
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def client(monkeypatch: pytest.MonkeyPatch) -> Iterator[TestClient]:
    url = os.environ.get("DATABASE_URL")
    if url is None or "APP_DATABASE_URL" not in os.environ:
        pytest.skip("Database URLs are not set: start Postgres and run the migrations first")
    monkeypatch.setenv("PASS_VERIFY_KEY", PUBLIC_KEY)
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
    response = client.get("/tenant", headers=show_pass(SHOP_A))
    assert response.status_code == 200
    assert response.json()["name"] == "Gateway Shop A"


def test_shop_b_gets_its_own_row(client: TestClient) -> None:
    response = client.get("/tenant", headers=show_pass(SHOP_B))
    assert response.status_code == 200
    assert response.json()["name"] == "Gateway Shop B"


def test_unknown_shop_sees_nothing(client: TestClient) -> None:
    response = client.get("/tenant", headers=show_pass(uuid.uuid4()))
    assert response.status_code == 404


def test_request_without_a_pass_is_refused(client: TestClient) -> None:
    response = client.get("/tenant")
    assert response.status_code == 401


def test_only_saying_the_shop_name_is_refused(client: TestClient) -> None:
    response = client.get("/tenant", headers={"X-Tenant-Id": str(SHOP_B)})
    assert response.status_code == 401


def test_made_up_pass_is_refused(client: TestClient) -> None:
    response = client.get("/tenant", headers={"Authorization": "Bearer let-me-in"})
    assert response.status_code == 401


def test_header_cannot_change_the_shop_in_the_pass(client: TestClient) -> None:
    headers = show_pass(SHOP_A) | {"X-Tenant-Id": str(SHOP_B)}
    response = client.get("/tenant", headers=headers)
    assert response.json()["name"] == "Gateway Shop A"


def test_reused_connection_forgets_the_last_shop(client: TestClient) -> None:
    with get_engine().begin() as conn:
        first_pid = conn.execute(text("SELECT pg_backend_pid()")).scalar_one()

    response = client.get("/tenant", headers=show_pass(SHOP_A))
    assert response.json()["name"] == "Gateway Shop A"

    # Borrow the connection again, this time without naming a shop.
    with get_engine().begin() as conn:
        second_pid = conn.execute(text("SELECT pg_backend_pid()")).scalar_one()
        rows = conn.execute(text("SELECT tenant_id FROM core.tenant")).all()

    assert second_pid == first_pid  # the same connection really was reused
    assert rows == []
