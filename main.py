#!/usr/bin/env python3
"""Copy the kitten entry image to the grader's output folder.

The picture shows a tiny cream-and-white kitten that has just
been caught with its paw in a bowl of cream. No network is used
and only the standard library is needed.

After copying, this script reads the copied file back, confirms
it is byte-for-byte the same as the shipped image, measures its
size, and refuses to finish quietly if it is over the contest
limits: at most 1,048,576 bytes and at most 1024 pixels on a side.
"""
import os
import pathlib
import shutil
import struct
import sys

HERE = pathlib.Path(__file__).resolve().parent
DEST = pathlib.Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")) / "entry.png"

LIMIT_BYTES = 1_048_576
LIMIT_SIDE = 1024


def jpeg_dimensions(blob):
    """Return (width, height) for a JPEG blob, or None if it is not one."""
    if blob[:2] != b"\xff\xd8":
        return None
    pos = 2
    while pos + 9 <= len(blob) and blob[pos] == 0xFF:
        code = blob[pos + 1]
        if code == 0xFF:
            pos += 1
        elif code == 0x01 or 0xD0 <= code <= 0xD8:
            pos += 2
        elif 0xC0 <= code <= 0xCF and code not in (0xC4, 0xC8, 0xCC):
            tall, wide = struct.unpack(">HH", blob[pos + 5:pos + 9])
            return wide, tall
        elif code in (0xD9, 0xDA):
            return None
        else:
            pos += 2 + struct.unpack(">H", blob[pos + 2:pos + 4])[0]
    return None


def run():
    source = HERE / "entry.png"
    DEST.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, DEST)
    copied = DEST.read_bytes()
    if copied != source.read_bytes():
        print("copied file does not match entry.png", file=sys.stderr)
        raise SystemExit(1)
    dims = jpeg_dimensions(copied[:64 * 1024])
    faults = []
    if len(copied) > LIMIT_BYTES:
        faults.append(f"entry.png is {len(copied):,} bytes, over the {LIMIT_BYTES:,} byte limit")
    if dims is None:
        faults.append("entry.png could not be read as a JPEG")
    elif dims[0] > LIMIT_SIDE or dims[1] > LIMIT_SIDE:
        faults.append(f"entry.png is {dims[0]}x{dims[1]} pixels, over the {LIMIT_SIDE}x{LIMIT_SIDE} limit")
    if faults:
        print("gate check failed:", file=sys.stderr)
        for fault in faults:
            print(f"  {fault}", file=sys.stderr)
        raise SystemExit(1)
    print(f"copied entry.png to {DEST} ({len(copied):,} bytes, {dims[0]}x{dims[1]} pixels)")


if __name__ == "__main__":
    run()
