#!/usr/bin/env python3
"""Copy entry.png to $MAKEFUN_OUTPUT_DIR/entry.png, verify by sha256."""

import hashlib
import os
import shutil
import sys
from pathlib import Path


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(65536), b""):
            digest.update(block)
    return digest.hexdigest()


def main():
    source = Path(__file__).resolve().parent / "entry.png"
    if not source.is_file():
        print(f"missing source image: {source}", file=sys.stderr)
        return 1
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    destination = Path(output_dir) / "entry.png"
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, destination)

    source_hash = sha256_of(source)
    dest_hash = sha256_of(destination)
    print(f"source sha256: {source_hash}")
    print(f"dest   sha256: {dest_hash}")
    if source_hash != dest_hash:
        print("ERROR: sha256 mismatch", file=sys.stderr)
        return 1
    print("OK: output is byte-identical to entry.png")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
