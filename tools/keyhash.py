# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Print the SHA-256 of a file's raw bytes: keyhash.py FILE [--verify HASH]."""

from __future__ import annotations

import argparse
import hashlib
import sys
from pathlib import Path


def file_hash(path: Path) -> str:
    """Hash the bytes exactly as stored; nothing is parsed or re-saved."""
    with open(path, "rb") as handle:
        return hashlib.sha256(handle.read()).hexdigest()


def main(argv: list[str] | None = None) -> int:
    """Exit 0 on success or MATCH, 1 on MISMATCH, 2 if the file cannot be read."""
    parser = argparse.ArgumentParser(description="SHA-256 of a key file.")
    parser.add_argument("file", type=Path)
    parser.add_argument("--verify", metavar="HASH", help="print MATCH or MISMATCH")
    args = parser.parse_args(argv)
    try:
        digest = file_hash(args.file)
    except OSError as err:
        print(f"ERROR: cannot read {args.file}: {err}", file=sys.stderr)
        return 2
    if args.verify is None:
        print(digest)
        return 0
    match = digest == args.verify.strip().lower()
    print("MATCH" if match else "MISMATCH")
    return 0 if match else 1


if __name__ == "__main__":
    raise SystemExit(main())
