"""Command line tool: check a shop settings file, then write its seal next to it."""

import os
import sys
from pathlib import Path

from security.bundle import parse_bundle
from security.signing import sign


def main() -> None:
    path = Path(sys.argv[1])
    raw = path.read_bytes()
    bundle = parse_bundle(raw)
    signature_path = path.with_name(path.name + ".sig")
    signature_path.write_text(sign(raw, os.environ["TENANT_SIGNING_KEY"]) + "\n")
    print(f"Signed {bundle.name} version {bundle.version}: {signature_path}")


if __name__ == "__main__":
    main()
