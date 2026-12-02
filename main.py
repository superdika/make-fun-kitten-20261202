#!/usr/bin/env python3
"""make.fun entrypoint: copy entry.png to /output/entry.png.

Standard library only, no network. The image is an AI-generated
1024x1024 picture of a tiny fluffy cream-and-white kitten caught
stealing cream: a dab of cream on its pink nose, pink tongue out
licking its lips, huge wide surprised eyes looking straight at the
camera, one front paw resting on the rim of a small white ceramic
bowl of cream. The file is JPEG bytes (under 1 MiB) kept under the
name entry.png, which the gate allows: a PNG or a JPEG, told apart
by its first bytes, with the name staying entry.png.
Running this twice, from any directory, writes byte-identical output.

Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for
/output (as in the kit's starter main.ts), so `MAKEFUN_OUTPUT_DIR=out
python3 main.py` writes out/entry.png. After copying, the program
checks the written file against the gate's limits (at most 1 MiB,
at most 1024 by 1024 pixels) and against the source bytes, and
reports the result; a file past the limits is named on stderr, so a
local run shows it before submitting.
"""
import os
import pathlib
import shutil
import struct
import sys

HERE = pathlib.Path(__file__).resolve().parent
OUT = pathlib.Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")) / "entry.png"

MAX_BYTES = 1_048_576
MAX_WIDTH = 1024
MAX_HEIGHT = 1024


def picture_size(head: bytes):
    """Width and height from a PNG IHDR or a JPEG frame header, else None."""
    if head[:8] == b"\x89PNG\r\n\x1a\n" and head[12:16] == b"IHDR":
        return struct.unpack(">II", head[16:24])
    if head[:2] != b"\xff\xd8":
        return None
    at = 2
    while at + 9 <= len(head) and head[at] == 0xFF:
        marker = head[at + 1]
        if marker == 0xFF:
            at += 1
        elif marker == 0x01 or 0xD0 <= marker <= 0xD8:
            at += 2
        elif 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
            height, width = struct.unpack(">HH", head[at + 5:at + 9])
            return width, height
        elif marker in (0xD9, 0xDA):
            return None
        else:
            at += 2 + struct.unpack(">H", head[at + 2:at + 4])[0]
    return None


def main():
    src = HERE / "entry.png"
    OUT.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, OUT)
    written = OUT.read_bytes()
    if written != src.read_bytes():
        print("main.py: output differs from entry.png", file=sys.stderr)
        raise SystemExit(1)
    size = picture_size(written[:64 * 1024])
    problems = []
    if len(written) > MAX_BYTES:
        problems.append(f"entry.png is {len(written):,} bytes (max {MAX_BYTES:,})")
    if size is None:
        problems.append("entry.png is neither a PNG nor a JPEG whose size can be read")
    elif size[0] > MAX_WIDTH or size[1] > MAX_HEIGHT:
        problems.append(f"entry.png is {size[0]}x{size[1]} pixels (max {MAX_WIDTH}x{MAX_HEIGHT})")
    if problems:
        print("main.py: copied entry.png, but the gate refuses it:", file=sys.stderr)
        for problem in problems:
            print(f"  {problem}", file=sys.stderr)
        raise SystemExit(1)
    print(f"main.py: wrote {OUT} ({len(written):,} bytes, {size[0]}x{size[1]} pixels)")


if __name__ == "__main__":
    main()
