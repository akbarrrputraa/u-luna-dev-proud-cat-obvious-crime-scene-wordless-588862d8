#!/usr/bin/env python3
"""Proud Cat, Obvious Crime Scene: wordless picture entry.

The illustration ships beside this program as entry.png (1024x1024 PNG).
Running the program copies those exact bytes to /output/entry.png, which
is where the make.fun grader and judge look for the picture.
"""

import os
import shutil
import struct
import sys

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1_048_576  # the gate's 1 MiB cap
EXPECTED_SIZE = (1024, 1024)


def source_path():
    """Return the shipped illustration, found next to this file."""
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, "entry.png")


def check_png(path):
    """Fail loudly unless path is a whole 1024x1024 PNG under the cap."""
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        raise ValueError(f"entry.png is {size} bytes, over the 1 MiB cap")
    with open(path, "rb") as fh:
        header = fh.read(24)
    if len(header) < 24 or not header.startswith(PNG_SIGNATURE):
        raise ValueError("entry.png does not start with a PNG signature")
    # IHDR width and height are big-endian uint32s at bytes 16..24.
    width, height = struct.unpack(">II", header[16:24])
    if (width, height) != EXPECTED_SIZE:
        raise ValueError(f"entry.png is {width}x{height}, expected 1024x1024")
    return size


def output_dir():
    """Prefer /output (the grader); fall back to ./output for local runs."""
    try:
        os.makedirs("/output", exist_ok=True)
        probe = os.path.join("/output", ".write-probe")
        with open(probe, "wb") as fh:
            fh.write(b"ok")
        os.remove(probe)
        return "/output"
    except OSError:
        local = os.path.join(os.getcwd(), "output")
        os.makedirs(local, exist_ok=True)
        return local


def main():
    src = source_path()
    if not os.path.isfile(src):
        print(f"missing illustration: {src}", file=sys.stderr)
        return 1
    try:
        size = check_png(src)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    dest = os.path.join(output_dir(), "entry.png")
    # Copy the shipped bytes verbatim: every run is byte-identical.
    shutil.copyfile(src, dest)
    if os.path.getsize(dest) != size:
        print("copied file size does not match the source", file=sys.stderr)
        return 1
    print(f"wrote {dest} ({size} bytes, 1024x1024 PNG)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
