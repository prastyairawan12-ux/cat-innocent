#!/usr/bin/env python3
"""Emit the bundled entry image for 'One Image: The Cat Is Innocent'.

The picture itself ships in this repository as entry.png (JPEG bytes in a
.png-named file, which the bounty gate accepts: a whole PNG or JPEG, at
most 1 MiB, 1024 by 1024 pixels). This program validates that bundled file
and copies it byte-for-byte to /output/entry.png, so every run produces
exactly the same bytes.
"""

import hashlib
import os
import shutil
import stat
import sys

MAX_BYTES = 1_048_576  # 1 MiB, the gate's size cap
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
JPEG_MAGIC = b"\xff\xd8\xff"


def bundled_image_path():
    """Locate entry.png next to this script, wherever the repo is checked out."""
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, "entry.png")


def validate(path):
    """Check the bundled image is a regular file, within the cap, PNG or JPEG.

    A symlink is rejected (lstat, not stat) so the bytes that ship are the
    bytes that get judged, with no indirection to swap them later.
    """
    info = os.lstat(path)
    if not stat.S_ISREG(info.st_mode):
        raise SystemExit(f"bundled entry is not a regular file: {path}")
    if info.st_size == 0:
        raise SystemExit("bundled entry is empty")
    if info.st_size > MAX_BYTES:
        raise SystemExit(f"bundled entry is {info.st_size} bytes, over the 1 MiB cap")
    with open(path, "rb") as handle:
        head = handle.read(8)
    if not (head.startswith(PNG_MAGIC) or head.startswith(JPEG_MAGIC)):
        raise SystemExit("bundled entry is neither PNG nor JPEG (bad magic bytes)")
    return info.st_size


def digest(path):
    hasher = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def main():
    source = bundled_image_path()
    size = validate(source)
    source_hash = digest(source)

    output_dir = "/output"
    os.makedirs(output_dir, exist_ok=True)
    destination = os.path.join(output_dir, "entry.png")

    shutil.copyfile(source, destination)
    os.chmod(destination, 0o644)

    written = os.path.getsize(destination)
    if written != size:
        raise SystemExit(f"size mismatch: bundled {size} bytes, wrote {written}")
    if digest(destination) != source_hash:
        raise SystemExit("hash mismatch: output differs from the bundled image")

    print(f"wrote {destination}: {written} bytes, sha256 {source_hash}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
