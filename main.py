#!/usr/bin/env python3
"""Deliver the bundled front-page image as this entry's output.

The picture itself was already drawn by gen.py and ships in this
repository as entry.png. This entrypoint only copies those bytes to
the folder the grader reads, then proves the copy is intact: the
same SHA-256, a real PNG signature, exactly 1024 by 1024 pixels, and
no more than one mebibyte. No network, no third-party packages, and
the same bytes out on every run.
"""

import argparse
import hashlib
import os
import shutil
import struct

IMAGE_NAME = "entry.png"
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_BYTES = 1_048_576


def bundled_image_path():
    """Absolute path of the entry.png shipped beside this file."""
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, IMAGE_NAME)


def parse_options(argv):
    parser = argparse.ArgumentParser(
        description="Copy the bundled front-page image to the output folder.")
    parser.add_argument("--output", "-o", default=None,
                        help="exact destination file (overrides --out-dir)")
    parser.add_argument("--out-dir", default=None,
                        help="destination folder (default: $MAKEFUN_OUTPUT_DIR or /output)")
    return parser.parse_args(argv)


def destination_path(options):
    if options.output:
        return os.path.abspath(options.output)
    folder = options.out_dir or os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    return os.path.join(folder, IMAGE_NAME)


def check_image(path):
    """Return an error string when path is not a valid entry image."""
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        return "entry image is %d bytes, over the 1048576-byte cap" % size
    with open(path, "rb") as handle:
        head = handle.read(33)
    if head[:8] != PNG_MAGIC:
        return "entry image does not start with the PNG signature"
    width, height = struct.unpack(">II", head[16:24])
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        return "entry image is %dx%d, expected 1024x1024" % (width, height)
    return None


def digest(path):
    hasher = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(65536), b""):
            hasher.update(block)
    return hasher.hexdigest()


def run(argv=None):
    options = parse_options(argv)
    src = bundled_image_path()
    problem = check_image(src)
    if problem:
        print("error: " + problem)
        return 1
    dst = destination_path(options)
    os.makedirs(os.path.dirname(dst) or ".", exist_ok=True)
    shutil.copyfile(src, dst)
    if digest(dst) != digest(src):
        print("error: copied entry.png does not match the bundled bytes")
        return 1
    problem = check_image(dst)
    if problem:
        print("error: copied image failed validation: " + problem)
        return 1
    print("wrote %s (%d bytes)" % (dst, os.path.getsize(dst)))
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
