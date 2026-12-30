"""Signed passes: a short-lived note that proves which shop and which person is calling."""

import base64
from datetime import UTC, datetime, timedelta
from uuid import UUID

import jwt
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey
from pydantic import BaseModel, ConfigDict, Field, ValidationError

ISSUER = "omniagent"
AUDIENCE = "gateway"
LIFETIME = timedelta(minutes=15)


class BadPassError(Exception):
    """The pass is fake, changed, expired or incomplete, so the caller must not come in."""


class Caller(BaseModel):
    """Who is calling, as proved by the pass."""

    model_config = ConfigDict(frozen=True)

    tenant_id: UUID
    subject: str = Field(min_length=1)


def make_pass(caller: Caller, private_key: str, lifetime: timedelta = LIFETIME) -> str:
    """Write a pass for this caller and seal it with the private key."""
    key = Ed25519PrivateKey.from_private_bytes(base64.b64decode(private_key))
    now = datetime.now(UTC)
    claims = {
        "iss": ISSUER,
        "aud": AUDIENCE,
        "sub": caller.subject,
        "tenant_id": str(caller.tenant_id),
        "iat": now,
        "exp": now + lifetime,
    }
    return jwt.encode(claims, key, algorithm="EdDSA")


def read_pass(token: str, public_key: str) -> Caller:
    """Check the seal, the expiry and the names. Return the caller, or raise BadPassError."""
    key = Ed25519PublicKey.from_public_bytes(base64.b64decode(public_key))
    try:
        claims = jwt.decode(
            token,
            key,
            algorithms=["EdDSA"],
            issuer=ISSUER,
            audience=AUDIENCE,
            options={"require": ["iss", "aud", "sub", "exp"]},
        )
        return Caller.model_validate(
            {"tenant_id": claims.get("tenant_id"), "subject": claims["sub"]}
        )
    except (jwt.InvalidTokenError, ValidationError) as exc:
        raise BadPassError("The pass was refused") from exc
