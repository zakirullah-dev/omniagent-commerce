"""Gateway service: the front door (edge API) of OmniAgent-Commerce."""

from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import Connection, text

from gateway.db import tenant_connection

app = FastAPI(title="OmniAgent-Commerce Gateway")


@app.get("/health")
def health() -> dict[str, str]:
    """Tell callers the service is alive."""
    return {"status": "ok"}


@app.get("/tenant")
def current_tenant(conn: Annotated[Connection, Depends(tenant_connection)]) -> dict[str, str]:
    """Show the shop this request belongs to. Row-level security hides every other shop."""
    row = conn.execute(text("SELECT tenant_id, name, status FROM core.tenant")).one_or_none()
    if row is None:
        raise HTTPException(status_code=404, detail="Unknown tenant")
    return {"tenant_id": str(row.tenant_id), "name": row.name, "status": row.status}
