#!/usr/bin/env python3
"""Copy favorite filenames from a downloaded gallery folder into a separate folder."""

from __future__ import annotations

import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path


def valid_jpeg(path: Path) -> bool:
    try:
        with path.open("rb") as handle:
            start = handle.read(3)
            handle.seek(-2, 2)
            end = handle.read(2)
        return start == b"\xff\xd8\xff" and end == b"\xff\xd9"
    except OSError:
        return False


def main() -> int:
    if len(sys.argv) not in {3, 4}:
        print("Usage: python3 scripts/copy_favorites.py IHSGRAD26 favorites.json [output-folder]", file=sys.stderr)
        return 2

    gallery = sys.argv[1].strip()
    favorites_json = Path(sys.argv[2])
    out_dir = Path(sys.argv[3]) if len(sys.argv) == 4 else Path(f"{gallery}-favorites")
    src_dir = Path(gallery)
    names = json.loads(favorites_json.read_text())

    out_dir.mkdir(exist_ok=True)
    copied = []
    missing = []
    invalid = []

    for name in names:
        src = src_dir / name
        dst = out_dir / name
        if not src.exists():
            missing.append(name)
            continue
        if not dst.exists() or dst.stat().st_size != src.stat().st_size:
            shutil.copy2(src, dst)
        copied.append(name)
        if not valid_jpeg(dst):
            invalid.append(name)

    report = {
        "gallery": gallery,
        "source_folder": str(src_dir.resolve()),
        "favorites_folder": str(out_dir.resolve()),
        "expected_favorites": len(names),
        "copied_or_present": len(copied),
        "missing_count": len(missing),
        "missing": missing,
        "invalid_jpegs_count": len(invalid),
        "invalid_jpegs": invalid,
        "finished_at": datetime.now(timezone.utc).isoformat(),
    }
    Path(f"{gallery}-favorites-report.json").write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))
    return 0 if not missing and not invalid else 1


if __name__ == "__main__":
    raise SystemExit(main())

