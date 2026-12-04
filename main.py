#!/usr/bin/env python3
"""Validate entry.png and copy it to the output directory.

Reads only the bundled entry.png, checks it is a whole, well-formed
PNG of the expected size, and writes the same bytes to
$MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).
Exits 1 on any corruption so a broken image can never be submitted.
"""

import os
import struct
import sys
import zlib

PNG_SIG = b"\x89PNG\r\n\x1a\n"
EXPECTED_W, EXPECTED_H = 1024, 1024
MAX_BYTES = 1048576


def fail(msg):
    print(f"main.py: invalid entry.png: {msg}", file=sys.stderr)
    return 1


def validate(data):
    if len(data) > MAX_BYTES:
        return f"too large: {len(data)} bytes > {MAX_BYTES}"
    if len(data) < 8 or data[:8] != PNG_SIG:
        return "bad PNG signature"
    pos = 8
    seen_ihdr = False
    seen_idat = False
    seen_iend = False
    width = height = None
    while pos < len(data):
        if pos + 8 > len(data):
            return "truncated chunk header"
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        ctype = data[pos + 4:pos + 8]
        end = pos + 12 + length
        if end > len(data):
            return f"truncated chunk {ctype!r}"
        body = data[pos + 8:pos + 8 + length]
        crc_stored = struct.unpack(">I", data[pos + 8 + length:pos + 12 + length])[0]
        crc_actual = zlib.crc32(ctype + body) & 0xFFFFFFFF
        if crc_stored != crc_actual:
            return f"bad CRC in chunk {ctype!r}"
        if ctype == b"IHDR":
            if seen_ihdr:
                return "duplicate IHDR"
            if length != 13:
                return "bad IHDR length"
            width, height, depth, ctype_id = struct.unpack(">IIBB", body[:10])
            if (width, height) != (EXPECTED_W, EXPECTED_H):
                return f"wrong size {width}x{height}, expected 1024x1024"
            if depth != 8 or ctype_id != 2:
                return f"unsupported PNG type depth={depth} color={ctype_id}"
            seen_ihdr = True
        if ctype == b"IDAT":
            if not seen_ihdr:
                return "IDAT before IHDR"
            if length == 0:
                return "empty IDAT chunk"
            seen_idat = True
        if ctype == b"IEND":
            if end != len(data):
                return "trailing data after IEND"
            seen_iend = True
            break
        pos = end
    if not seen_ihdr:
        return "missing IHDR"
    if not seen_idat:
        return "missing IDAT"
    if not seen_iend:
        return "missing IEND"
    return None


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    try:
        with open(src, "rb") as f:
            data = f.read()
    except OSError as exc:
        return fail(f"cannot read entry.png: {exc}")
    err = validate(data)
    if err:
        return fail(err)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    with open(dst, "wb") as f:
        f.write(data)
    print(f"main.py: wrote {dst} ({len(data)} bytes, 1024x1024 PNG)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
