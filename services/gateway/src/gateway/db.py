"""Database access for the gateway: every connection is tied to one shop (tenant)."""

import os
from collections.abc import Iterator
from functools import cache
from typing import Annotated

from fastapi import Depends
from sqlalchemy import Connection, Engine, create_engine, text

from gateway.identity import current_caller
from security.passes import Caller


@cache
def get_engine() -> Engine:
    """Create the connection pool once, logged in as app_user (never the admin)."""
    return create_engine(os.environ["APP_DATABASE_URL"])


def tenant_connection(
    caller: Annotated[Caller, Depends(current_caller)],
) -> Iterator[Connection]:
    """Open one transaction that can only see rows of the shop named in the caller's pass."""
    with get_engine().begin() as conn:
        # Name the shop for this transaction only; it is forgotten at commit or rollback.
        conn.execute(
            text("SELECT set_config('app.tenant_id', :tenant_id, true)"),
            {"tenant_id": str(caller.tenant_id)},
        )
        yield conn
