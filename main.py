#!/usr/bin/env python3
"""Entry point for the 3 December 2026 world-news image.

Reads entry.png from this repository, checks that it is a whole, valid
PNG inside the competition gates, and copies it to the output directory
named by MAKEFUN_OUTPUT_DIR (default /output).

Standard library only. No network, no clock, no randomness: given the
same entry.png the program always writes the same bytes.
"""

import hashlib
import os
import struct
import sys
import zlib

MAX_BYTES = 1048576
MAX_WIDTH = 1024
MAX_HEIGHT = 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def fail(message):
    print("main.py: error: " + message, file=sys.stderr)
    sys.exit(1)


def check_png(data):
    """Walk every chunk verifying its CRC; return (width, height)."""
    if len(data) < 8 or data[:8] != PNG_MAGIC:
        raise ValueError("not a PNG file (bad magic bytes)")
    pos = 8
    width = height = None
    seen_iend = False
    first = True
    while pos < len(data):
        if pos + 8 > len(data):
            raise ValueError("truncated chunk header at offset %d" % pos)
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        ctype = data[pos + 4:pos + 8]
        if first and ctype != b"IHDR":
            raise ValueError("first chunk is %s, not IHDR"
                             % ctype.decode("latin-1"))
        first = False
        end = pos + 8 + length + 4
        if end > len(data):
            raise ValueError("truncated %s chunk" % ctype.decode("latin-1"))
        chunk = data[pos + 4:end - 4]
        stored_crc = struct.unpack(">I", data[end - 4:end])[0]
        if zlib.crc32(chunk) & 0xFFFFFFFF != stored_crc:
            raise ValueError("bad CRC in %s chunk" % ctype.decode("latin-1"))
        if ctype == b"IHDR":
            if length != 13:
                raise ValueError("IHDR chunk has wrong length")
            width, height = struct.unpack(">II", data[pos + 8:pos + 16])
        if ctype == b"IEND":
            seen_iend = True
            if end != len(data):
                raise ValueError("trailing bytes after IEND chunk")
            break
        pos = end
    if width is None:
        raise ValueError("no IHDR chunk found")
    if not seen_iend:
        raise ValueError("no IEND chunk found")
    return width, height


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    dest = os.path.join(out_dir, "entry.png")

    if not os.path.isfile(source):
        fail("entry.png not found next to main.py")
    if os.path.realpath(source) == os.path.realpath(dest):
        fail("output path is the same file as entry.png")

    with open(source, "rb") as handle:
        data = handle.read()

    if len(data) > MAX_BYTES:
        fail("entry.png is %d bytes, over the %d-byte limit"
             % (len(data), MAX_BYTES))

    try:
        width, height = check_png(data)
    except ValueError as exc:
        fail("invalid PNG: %s" % exc)

    if width > MAX_WIDTH or height > MAX_HEIGHT:
        fail("image is %dx%d, over the %dx%d limit"
             % (width, height, MAX_WIDTH, MAX_HEIGHT))

    os.makedirs(out_dir, exist_ok=True)
    with open(dest, "wb") as handle:
        handle.write(data)

    digest = hashlib.sha256(data).hexdigest()
    with open(dest, "rb") as handle:
        written = handle.read()
    if hashlib.sha256(written).hexdigest() != digest:
        fail("written copy does not match entry.png")
    if len(written) != len(data):
        fail("written copy has wrong size")

    print("main.py: wrote %s (%d bytes, %dx%d, sha256 %s)"
          % (dest, len(data), width, height, digest))


if __name__ == "__main__":
    main()
