"""Database access for the gateway: every connection is tied to one shop (tenant)."""

import os
import uuid
from collections.abc import Iterator
from functools import cache
from typing import Annotated

from fastapi import Header
from sqlalchemy import Connection, Engine, create_engine, text


@cache
def get_engine() -> Engine:
    """Create the connection pool once, logged in as app_user (never the admin)."""
    return create_engine(os.environ["APP_DATABASE_URL"])


def tenant_connection(
    tenant_id: Annotated[uuid.UUID, Header(alias="X-Tenant-Id")],
) -> Iterator[Connection]:
    """Open one transaction that can only see rows of the shop named in X-Tenant-Id."""
    with get_engine().begin() as conn:
        # Name the shop for this transaction only; it is forgotten at commit or rollback.
        conn.execute(
            text("SELECT set_config('app.tenant_id', :tenant_id, true)"),
            {"tenant_id": str(tenant_id)},
        )
        yield conn
