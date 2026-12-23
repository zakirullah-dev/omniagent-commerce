"""Shop settings bundle: one small file per shop, checked before anyone uses it."""

from typing import Annotated, Literal
from uuid import UUID

import yaml
from pydantic import BaseModel, ConfigDict, Field

LanguageCode = Annotated[str, Field(pattern=r"^[a-z]{2}$")]


class TenantBundle(BaseModel):
    """The settings one shop is allowed to have. Anything ese is refused."""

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
