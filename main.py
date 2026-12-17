#!/usr/bin/env python3
"""The Leaning Trophy - one image for make.fun.

Writes the shipped 1024x1024 artwork (a tiny flour-dusted kitchen robot
proudly presenting its hilariously lopsided first sourdough loaf) to
/output/entry.png. The gate accepts a whole PNG or JPEG at most 1 MiB;
the artwork ships as a quality-90 JPEG of about 275 KB, so its bytes go
to the output path unchanged. Standard library only, fully
deterministic: every run writes byte-identical output.
"""

import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ARTWORK = os.path.join(HERE, "artwork.jpg")


def output_dir():
    """Grader output directory, with the local-check fallback."""
    return os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"


def clear_contents(path):
    """Remove what is inside path, never path itself (a mount point)."""
    for name in os.listdir(path):
        target = os.path.join(path, name)
        if os.path.isdir(target) and not os.path.islink(target):
            shutil.rmtree(target)
        else:
            os.remove(target)


def jpeg_size(data):
    """Parse (width, height) from a JPEG's start-of-frame segment.

    Walks the marker segments after the SOI marker; returns None when
    the bytes are not a whole JPEG (bad SOI, truncated segment, or no
    frame header before the scan data).
    """
    if len(data) < 4 or data[0] != 0xFF or data[1] != 0xD8:
        return None
    if data[-2] != 0xFF or data[-1] != 0xD9:
        return None
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            return None
        marker = data[pos + 1]
        if marker in (0xC0, 0xC1, 0xC2):  # SOF0/1/2 carry the size
            height = (data[pos + 5] << 8) | data[pos + 6]
            width = (data[pos + 7] << 8) | data[pos + 8]
            return width, height
        if marker == 0xDA:  # scan data starts; no frame header seen
            return None
        length = (data[pos + 2] << 8) | data[pos + 3]
        if length < 2:
            return None
        pos += 2 + length
    return None


def main():
    if not os.path.isfile(ARTWORK):
        print(f"missing artwork: {ARTWORK}", file=sys.stderr)
        return 1
    with open(ARTWORK, "rb") as source:
        data = source.read()
    # Self-check against the gate before writing anything: a whole
    # 1024x1024 JPEG of at most 1 MiB, or the entry is never judged.
    if len(data) > 1024 * 1024:
        print(f"artwork over 1 MiB: {len(data)} bytes", file=sys.stderr)
        return 1
    if jpeg_size(data) != (1024, 1024):
        print(f"artwork is not a 1024x1024 JPEG: {jpeg_size(data)}",
              file=sys.stderr)
        return 1
    out = output_dir()
    os.makedirs(out, exist_ok=True)
    clear_contents(out)
    destination = os.path.join(out, "entry.png")
    with open(destination, "wb") as sink:
        sink.write(data)
    print(f"wrote {destination} ({len(data)} bytes, 1024x1024 JPEG)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
