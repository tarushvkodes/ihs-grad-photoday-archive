#!/usr/bin/env python3
"""Download the watermarked original JPGs listed in a PhotoDay manifest."""

from __future__ import annotations

import concurrent.futures as futures
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen


def valid_jpeg(path: Path) -> bool:
    try:
        if path.stat().st_size < 1000:
            return False
        with path.open("rb") as handle:
            start = handle.read(3)
            handle.seek(-2, os.SEEK_END)
            end = handle.read(2)
        return start == b"\xff\xd8\xff" and end == b"\xff\xd9"
    except OSError:
        return False


def download_one(out_dir: Path, photo: dict) -> tuple[str, str, int, str | None]:
    name = photo.get("download_filename") or photo.get("filename") or f"{photo.get('id')}.jpg"
    dest = out_dir / name
    if dest.exists() and valid_jpeg(dest):
        return ("ok_existing", name, dest.stat().st_size, None)

    part = dest.with_suffix(dest.suffix + ".part")
    last_error = None
    for attempt in range(1, 6):
        try:
            req = Request(photo["url"], headers={
                "User-Agent": "Mozilla/5.0 PhotoDay archival script",
                "Accept": "image/avif,image/webp,image/apng,image/svg+xml,image/*,*/*;q=0.8",
            })
            with urlopen(req, timeout=90) as response, part.open("wb") as handle:
                while True:
                    chunk = response.read(512 * 1024)
                    if not chunk:
                        break
                    handle.write(chunk)
            if valid_jpeg(part):
                part.replace(dest)
                return ("ok_downloaded", name, dest.stat().st_size, None)
            last_error = f"invalid_jpeg size={part.stat().st_size if part.exists() else 0}"
            part.unlink(missing_ok=True)
        except HTTPError as exc:
            last_error = f"HTTP {exc.code}"
            part.unlink(missing_ok=True)
            if exc.code in {400, 401, 403, 404, 500}:
                break
        except Exception as exc:
            last_error = f"{type(exc).__name__}: {exc}"
            part.unlink(missing_ok=True)
        time.sleep(min(20, 1.7 ** attempt))
    return ("failed", name, 0, last_error)


def main() -> int:
    if len(sys.argv) not in {2, 3}:
        print("Usage: python3 scripts/download_gallery.py IHSGRAD26 [workers]", file=sys.stderr)
        return 2

    gallery = sys.argv[1].strip()
    workers = int(sys.argv[2]) if len(sys.argv) == 3 else 24
    manifest_path = Path(f"{gallery}-manifest.json")
    manifest = json.loads(manifest_path.read_text())
    photos = manifest["photos"]
    out_dir = Path(gallery)
    out_dir.mkdir(exist_ok=True)

    start = time.time()
    counts = {"ok_existing": 0, "ok_downloaded": 0, "failed": 0}
    failures: list[dict] = []

    with futures.ThreadPoolExecutor(max_workers=workers) as executor:
        pending = [executor.submit(download_one, out_dir, photo) for photo in photos]
        for index, future in enumerate(futures.as_completed(pending), start=1):
            status, name, size, error = future.result()
            counts[status] = counts.get(status, 0) + 1
            if status == "failed":
                failures.append({"filename": name, "error": error})
            if index % 500 == 0 or index == len(photos):
                elapsed = time.time() - start
                print(f"{index}/{len(photos)} complete; failed={counts['failed']}; rate={index / elapsed:.1f}/s")

    expected_names = {photo.get("download_filename") or photo.get("filename") for photo in photos}
    actual = {path.name for path in out_dir.glob("*.jpg")}
    invalid = [path.name for path in out_dir.glob("*.jpg") if not valid_jpeg(path)]

    report = {
        "gallery": gallery,
        "finished_at": datetime.now(timezone.utc).isoformat(),
        "expected": len(photos),
        "counts": counts,
        "folder": str(out_dir.resolve()),
        "actual_jpegs": len(actual),
        "missing_count": len(expected_names - actual),
        "missing": sorted(expected_names - actual)[:200],
        "extra_count": len(actual - expected_names),
        "extra": sorted(actual - expected_names)[:200],
        "invalid_jpegs_count": len(invalid),
        "invalid_jpegs": invalid[:200],
        "failure_count": len(failures),
        "failures": failures[:500],
        "elapsed_seconds": round(time.time() - start, 2),
    }
    Path(f"{gallery}-download-report.json").write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))
    return 0 if not failures and not invalid else 1


if __name__ == "__main__":
    raise SystemExit(main())

