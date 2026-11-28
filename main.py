#!/usr/bin/env python3
"""news-image-20261127 entrypoint: copy the committed entry.png to /output.

The image is rendered at build time by build_image.py and committed as
entry.png. This entrypoint only copies it, using the standard library, so
the grading run is deterministic and needs no network.
"""
import hashlib
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")

# SHA-256 of the committed entry.png (filled in after the render).
# Rendered 2026-11-28: 1024x1024, 729575 bytes, verified byte-identical
# across two independent main.py runs.
EXPECTED_SHA256 = "d9010cd41e1ab0685e2e239c703d76d5097aebb061a8f857febb0fcea6dcfe2e"


def main():
    out_dir = sys.argv[1] if len(sys.argv) > 1 else "/output"
    os.makedirs(out_dir, exist_ok=True)
    digest = hashlib.sha256()
    with open(SRC, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            digest.update(chunk)
    actual = digest.hexdigest()
    if EXPECTED_SHA256 and actual != EXPECTED_SHA256:
        raise SystemExit(
            f"entry.png sha256 mismatch: got {actual}, "
            f"expected {EXPECTED_SHA256}"
        )
    shutil.copyfile(SRC, os.path.join(out_dir, "entry.png"))
    print(f"copied entry.png ({os.path.getsize(SRC)} bytes) "
          f"sha256={actual} to {out_dir}")


if __name__ == "__main__":
    main()
