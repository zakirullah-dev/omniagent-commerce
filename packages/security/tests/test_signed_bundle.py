"""A settings file is loaded only if its seal is unbroken and it is the right shop's file."""

import hashlib
from pathlib import Path
from uuid import UUID

import pytest

from security.bundle import WrongTenantError, load_bundle
from security.signing import BadSignatureError, generate_keys, sign

DEMO_BUNDLE = Path(__file__).parents[3] / "tenants" / "demo-shop" / "bundle.yaml"
DEMO_SHOP = UUID("7c9e6679-7425-40de-944b-e07fc1f90ae7")
OTHER_SHOP = UUID("11111111-1111-1111-1111-111111111111")
PRIVATE_KEY, PUBLIC_KEY = generate_keys()


@pytest.fixture
def signed_file(tmp_path: Path) -> Path:
    """A sealed copy of the demo shop's settings in a throwaway folder."""
    path = tmp_path / "bundle.yaml"
    path.write_bytes(DEMO_BUNDLE.read_bytes())
    (tmp_path / "bundle.yaml.sig").write_text(sign(path.read_bytes(), PRIVATE_KEY))
    return path


def test_untouched_file_loads(signed_file: Path) -> None:
    bundle, fingerprint = load_bundle(signed_file, DEMO_SHOP, PUBLIC_KEY)
    assert bundle.refund_limit_minor == 5000
    assert fingerprint == hashlib.sha256(signed_file.read_bytes()).hexdigest()


def test_changed_refund_limit_is_refused(signed_file: Path) -> None:
    text = signed_file.read_text()
    signed_file.write_text(text.replace("refund_limit_minor: 5000", "refund_limit_minor: 500000"))

    with pytest.raises(BadSignatureError):
        load_bundle(signed_file, DEMO_SHOP, PUBLIC_KEY)


def test_seal_from_another_key_is_refused(signed_file: Path) -> None:
    stranger_key, _ = generate_keys()
    signature = sign(signed_file.read_bytes(), stranger_key)
    signed_file.with_name("bundle.yaml.sig").write_text(signature)

    with pytest.raises(BadSignatureError):
        load_bundle(signed_file, DEMO_SHOP, PUBLIC_KEY)


def test_missing_seal_is_refused(signed_file: Path) -> None:
    signed_file.with_name("bundle.yaml.sig").unlink()

    with pytest.raises(FileNotFoundError):
        load_bundle(signed_file, DEMO_SHOP, PUBLIC_KEY)


def test_another_shops_file_is_refused(signed_file: Path) -> None:
    with pytest.raises(WrongTenantError):
        load_bundle(signed_file, OTHER_SHOP, PUBLIC_KEY)
