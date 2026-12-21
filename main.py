#!/usr/bin/env python3
"""Entry point: copy the bundled artwork to the output directory.

Stdlib only. Honours MAKEFUN_OUTPUT_DIR, falls back to /output.
Never deletes the output directory; works from any cwd.
"""
import os
import shutil
import sys
from pathlib import Path


def main() -> int:
    here = Path(__file__).resolve().parent
    src = here / "artwork.png"
    if not src.is_file():
        print(f"missing artwork: {src}", file=sys.stderr)
        return 1
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    out_dir.mkdir(parents=True, exist_ok=True)
    dst = out_dir / "entry.png"
    shutil.copyfile(src, dst)
    print(f"wrote {dst} ({dst.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
