#!/usr/bin/env python3
"""Copy this entry's one-line bug report into the output directory.

The harness points MAKEFUN_OUTPUT_DIR at the folder it will read from.
This script does exactly one job: place an untouched copy of the
entry.txt sitting next to it into that folder, then prove the copy
matches the original byte for byte. Anything unexpected is an error,
reported loudly with a non-zero exit instead of a silent bad entry.
"""

import os
import shutil
import sys
from pathlib import Path


def fail(message: str) -> "SystemExit":
    """Print a clear error to stderr and hand back the exit to raise."""
    print(f"error: {message}", file=sys.stderr)
    return SystemExit(1)


def main() -> int:
    here = Path(__file__).resolve().parent
    source = here / "entry.txt"
    if not source.is_file():
        raise fail(f"entry.txt not found beside main.py ({source})")

    raw_target = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    if not raw_target:
        raise fail("MAKEFUN_OUTPUT_DIR is not set; nowhere to write the entry")

    out_dir = Path(raw_target)
    try:
        out_dir.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        raise fail(f"cannot create output directory {out_dir}: {exc}") from exc
    if not out_dir.is_dir():
        raise fail(f"output path exists but is not a directory: {out_dir}")

    destination = out_dir / "entry.txt"
    if destination.resolve() == source.resolve():
        # Writing onto ourselves would be a no-op at best; refuse so a
        # misconfigured output dir cannot masquerade as a real copy.
        raise fail("output directory is the repo itself; refusing to copy onto the source")

    original = source.read_bytes()
    if not original.strip():
        raise fail("entry.txt is empty; there is no line to enter")

    try:
        shutil.copyfile(source, destination)
    except OSError as exc:
        raise fail(f"failed to copy {source} to {destination}: {exc}") from exc

    copied = destination.read_bytes()
    if copied != original:
        raise fail(
            "copied entry.txt does not match the original "
            f"({len(copied)} bytes written vs {len(original)} bytes expected)"
        )

    print(f"wrote {destination} ({len(copied)} bytes, verified identical)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
