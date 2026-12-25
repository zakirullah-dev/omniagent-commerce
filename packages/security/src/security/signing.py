"""Seal a file with a private key, and check the seal with the matching public key."""

import base64

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey


class BadSignatureError(Exception):
    """The seal does not match the file, so the file must not be used."""


def generate_keys() -> tuple[str, str]:
    """Make a new pair of keys: (private, public), each as one line of text."""
    private = Ed25519PrivateKey.generate()
    return (
        base64.b64encode(private.private_bytes_raw()).decode(),
        base64.b64encode(private.public_key().public_bytes_raw()).decode(),
    )


def sign(data: bytes, private_key: str) -> str:
    """Make the seal for these exact bytes."""
    key = Ed25519PrivateKey.from_private_bytes(base64.b64decode(private_key))
    return base64.b64encode(key.sign(data)).decode()


def verify(data: bytes, signature: str, public_key: str) -> None:
    """Do nothing if the seal is right; raise BadSignatureError if it is not."""
    key = Ed25519PublicKey.from_public_bytes(base64.b64decode(public_key))
    try:
        key.verify(base64.b64decode(signature, validate=True), data)
    except (InvalidSignature, ValueError) as exc:
        raise BadSignatureError("The signature does not match the file") from exc
