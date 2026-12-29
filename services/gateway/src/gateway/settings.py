"""Accept a shop's settings file only if it is not older than the last accepted one."""

import uuid

from sqlalchemy import Connection, text


class OldSettingsError(Exception):
    """The file is older than the last accepted one, or reuses its number with other contents."""


# One UPDATE both checks and saves, so two workers can never slip past each other.
ACCEPT_SETTINGS = text("""
    UPDATE core.tenant
    SET config_version = :version, config_hash = :fingerprint
    WHERE tenant_id = :tenant_id
      AND (
          config_version < :version
          OR (config_version = :version AND config_hash = :fingerprint)
      )
""")


def accept_settings(conn: Connection, tenant_id: uuid.UUID, version: int, fingerprint: str) -> None:
    """Remember this file as the shop's latest, or raise OldSettingsError."""
    result = conn.execute(
        ACCEPT_SETTINGS,
        {"tenant_id": tenant_id, "version": version, "fingerprint": fingerprint},
    )
    if result.rowcount == 0:
        raise OldSettingsError(f"Settings version {version} was refused for shop {tenant_id}")
