#!/usr/bin/env python3
"""Caught Red-Handed: The Guilty Cat.

Writes one 1024x1024 PNG to /output/entry.png: an orange tabby caught
beside a freshly knocked-over coffee mug, both paws raised in surrender
under an interrogation spotlight, one paw still dripping coffee, eyes
glancing sideways in pretended innocence, captioned "I WANT MY LAWYER."

The picture was generated with an AI image model for this bounty (two
render rounds: the second sharpened the sideways guilty glance and the
worried eyebrows) and ships in this repository as guilty-cat.png. This
program validates the asset against the bounty's gate -- a whole PNG,
exactly 1024x1024, at most 1 MiB -- then copies those exact bytes to
the output path the grader reads, so every run is byte-identical.
"""

import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "guilty-cat.png")
OUTPUT_DIR = "/output"
OUTPUT = os.path.join(OUTPUT_DIR, "entry.png")

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_BYTES = 1_048_576  # the gate's 1 MiB cap


def check_asset(path: str) -> bytes:
    """Return the asset bytes, or raise ValueError if it breaks the gate."""
    with open(path, "rb") as handle:
        data = handle.read()
    if len(data) > MAX_BYTES:
        raise ValueError(f"image is {len(data)} bytes, over the 1 MiB cap")
    if not data.startswith(PNG_SIGNATURE):
        raise ValueError("image asset is not a PNG")
    # The IHDR chunk follows the 8-byte signature: length (4), type (4),
    # then width and height as big-endian 32-bit integers.
    if data[12:16] != b"IHDR":
        raise ValueError("PNG has no IHDR chunk where one belongs")
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise ValueError(
            f"image is {width}x{height}, expected "
            f"{EXPECTED_WIDTH}x{EXPECTED_HEIGHT}"
        )
    if b"IEND" not in data[-16:]:
        raise ValueError("PNG looks truncated: no IEND near the end")
    return data


def main() -> int:
    try:
        data = check_asset(SOURCE)
    except (OSError, ValueError) as error:
        print(f"guilty-cat.png: {error}", file=sys.stderr)
        return 1

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    # Write beside the target, then rename, so a reader never sees a
    # half-written entry.png. Only the file we create gets a chmod;
    # the output directory itself is the grader's, never touched.
    staging = os.path.join(OUTPUT_DIR, ".entry.png.tmp")
    with open(staging, "wb") as handle:
        handle.write(data)
    os.chmod(staging, 0o644)
    os.replace(staging, OUTPUT)
    print(f"wrote {OUTPUT} ({len(data)} bytes, 1024x1024 PNG)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
