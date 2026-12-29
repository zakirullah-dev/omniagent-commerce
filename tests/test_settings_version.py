"""A shop's settings can move forward or stay the same, but never go back."""

import os
import uuid
from collections.abc import Iterator

import pytest
from sqlalchemy import Connection, create_engine, text
from sqlalchemy.exc import ProgrammingError

from gateway.settings import OldSettingsError, accept_settings

SHOP = uuid.UUID("00000000-0000-0000-0000-0000000000c1")


@pytest.fixture
def conn() -> Iterator[Connection]:
    """A connection as app_user for one pretend shop that has already accepted version 2."""
    url = os.environ.get("DATABASE_URL")
    if url is None:
        pytest.skip("DATABASE_URL is not set: start Postgres and run the migrations first")
    engine = create_engine(url)
    with engine.connect() as connection:
        connection.execute(
            text(
                "INSERT INTO core.tenant (tenant_id, name, region) VALUES (:id, 'Shop C', 'local')"
            ),
            {"id": SHOP},
        )
        connection.execute(text("SET LOCAL ROLE app_user"))
        connection.execute(
            text("SELECT set_config('app.tenant_id', :id, true)"),
            {"id": str(SHOP)},
        )
        accept_settings(connection, SHOP, 2, "march-file")
        yield connection
        # Nothing was committed, so this removes the pretend shop too.
        connection.rollback()
    engine.dispose()


def saved_version(conn: Connection) -> int:
    version: int = conn.execute(text("SELECT config_version FROM core.tenant")).scalar_one()
    return version


def test_same_file_again_is_accepted(conn: Connection) -> None:
    accept_settings(conn, SHOP, 2, "march-file")
    assert saved_version(conn) == 2


def test_older_file_is_refused(conn: Connection) -> None:
    with pytest.raises(OldSettingsError):
        accept_settings(conn, SHOP, 1, "january-file")
    assert saved_version(conn) == 2


def test_newer_file_is_accepted(conn: Connection) -> None:
    accept_settings(conn, SHOP, 3, "july-file")
    assert saved_version(conn) == 3


def test_same_number_with_other_contents_is_refused(conn: Connection) -> None:
    with pytest.raises(OldSettingsError):
        accept_settings(conn, SHOP, 2, "changed-file")


def test_app_cannot_change_the_shops_name(conn: Connection) -> None:
    with pytest.raises(ProgrammingError, match="permission denied"):
        conn.execute(text("UPDATE core.tenant SET name = 'Hacked'"))
