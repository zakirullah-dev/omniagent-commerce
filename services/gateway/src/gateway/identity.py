"""Who is calling? The gateway believes only a signed pass."""

import os
from typing import Annotated

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from security.passes import BadPassError, Caller, read_pass

bearer = HTTPBearer(auto_error=False)


def current_caller(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
) -> Caller:
    """Read the caller from the pass, or answer 401 if there is no good pass."""
    public_key = os.environ["PASS_VERIFY_KEY"]
    try:
        if credentials is None:
            raise BadPassError("No pass was shown")
        return read_pass(credentials.credentials, public_key)
    except BadPassError as exc:
        raise HTTPException(
            status_code=401,
            detail="A valid pass is required",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc
