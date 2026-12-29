"""Shop settings bundle: one small file per shop, checked before anyone uses it."""

import hashlib
from pathlib import Path
from typing import Annotated, Literal
from uuid import UUID

import yaml
from pydantic import BaseModel, ConfigDict, Field

from security.signing import verify

LanguageCode = Annotated[str, Field(pattern=r"^[a-z]{2}$")]


class TenantBundle(BaseModel):
    """The settings one shop is allowed to have. Anything else is refused."""

    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)

    schema_version: Literal[1]
    version: int = Field(ge=1)
    tenant_id: UUID = Field(strict=False)
    name: str = Field(min_length=1)
    languages: list[LanguageCode] = Field(min_length=1)
    currency: str = Field(pattern=r"^[A-Z]{3}$")
    refund_limit_minor: int = Field(ge=0)


def parse_bundle(raw: bytes) -> TenantBundle:
    """Parse a shop settings bundle from YAML."""
    return TenantBundle.model_validate(yaml.safe_load(raw))


class WrongTenantError(Exception):
    """The file is genuine, but it belongs to another shop."""


def load_bundle(path: Path, tenant_id: UUID, public_key: str) -> tuple[TenantBundle, str]:
    """Check the seal, the values and the shop. Return the settings and the file's fingerprint"""
    raw = path.read_bytes()
    signature = path.with_name(path.name + ".sig").read_text().strip()
    verify(raw, signature, public_key)
    bundle = parse_bundle(raw)
    if bundle.tenant_id != tenant_id:
        raise WrongTenantError(f"Expected {tenant_id}, but the file is for {bundle.tenant_id}")
    return bundle, hashlib.sha256(raw).hexdigest()
