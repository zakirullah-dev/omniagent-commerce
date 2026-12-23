"""The settings file is accepted only when every value is valid."""

from pathlib import Path

import pytest
from pydantic import ValidationError

from security.bundle import parse_bundle

DEMO_BUNDLE = Path(__file__).parents[3] / "tenants" / "demo-shop" / "bundle.yaml"


def test_demo_shop_bundle_is_valid() -> None:
    bundle = parse_bundle(DEMO_BUNDLE.read_bytes())

    assert bundle.name == "Demo Shop"
    assert bundle.languages == ["en", "ar"]
    assert bundle.refund_limit_minor == 5000


@pytest.mark.parametrize(
    ("good", "bad"),
    [
        ("refund_limit_minor: 5000", "refund_limit_minor: -1"),
        ("refund_limit_minor: 5000", 'refund_limit_minor: "5000"'),
        ("refund_limit_minor: 5000", "refund_limit_minor: 50.5"),
        ("refund_limit_minor: 5000", "refund_limt_minor: 5000"),
        ("languages: [en, ar]", "languages: []"),
        ("currency: USD", "currency: dollars"),
        ("tenant_id: 7c9e6679", "tenant_id: not-an-id"),
    ],
)
def test_bad_value_is_refused(good: str, bad: str) -> None:
    text = DEMO_BUNDLE.read_text()
    assert good in text

    with pytest.raises(ValidationError):
        parse_bundle(text.replace(good, bad).encode())
