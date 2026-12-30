"""A pass is accepted only if it is genuine, unchanged and still in date."""

from datetime import timedelta
from uuid import UUID

import pytest

from security.passes import BadPassError, Caller, make_pass, read_pass
from security.signing import generate_keys

SARA = Caller(tenant_id=UUID("00000000-0000-0000-0000-0000000000a1"), subject="sara")
SARA_IN_SHOP_B = Caller(tenant_id=UUID("00000000-0000-0000-0000-0000000000b1"), subject="sara")
PRIVATE_KEY, PUBLIC_KEY = generate_keys()
OMAR_KEY, _ = generate_keys()


def test_genuine_pass_names_the_caller() -> None:
    assert read_pass(make_pass(SARA, PRIVATE_KEY), PUBLIC_KEY) == SARA


def test_changed_shop_is_refused() -> None:
    header, _, seal = make_pass(SARA, PRIVATE_KEY).split(".")
    new_body = make_pass(SARA_IN_SHOP_B, OMAR_KEY).split(".")[1]

    with pytest.raises(BadPassError):
        read_pass(f"{header}.{new_body}.{seal}", PUBLIC_KEY)


def test_pass_from_another_key_is_refused() -> None:
    with pytest.raises(BadPassError):
        read_pass(make_pass(SARA_IN_SHOP_B, OMAR_KEY), PUBLIC_KEY)


def test_expired_pass_is_refused() -> None:
    old_pass = make_pass(SARA, PRIVATE_KEY, timedelta(minutes=-1))

    with pytest.raises(BadPassError):
        read_pass(old_pass, PUBLIC_KEY)
