#!/usr/bin/env python3
"""Build a local PhotoDay gallery manifest with image URLs."""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from photoday_api import api_get_json


def load_or_resolve_job(gallery: str) -> dict:
    job_path = Path(f"{gallery}-job.json")
    if job_path.exists():
        return json.loads(job_path.read_text())
    url = f"https://my.photoday.com/prod/jobs/resolve_by?gallery_path={gallery}"
    job, _headers = api_get_json(url)
    if not isinstance(job, dict):
        raise RuntimeError(f"Unexpected job response: {job!r}")
    job_path.write_text(json.dumps(job, indent=2))
    return job


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python3 scripts/build_manifest.py IHSGRAD26", file=sys.stderr)
        return 2

    gallery = sys.argv[1].strip()
    job = load_or_resolve_job(gallery)
    job_id = job["id"]

    photos: list[dict] = []
    page = 1
    per_page = 1000

    while True:
        url = f"https://my.photoday.com/prod/jobs/{job_id}/photos?page={page}&per_page={per_page}"
        data, headers = api_get_json(url)
        if not isinstance(data, list):
            raise RuntimeError(f"Unexpected photos response on page {page}: {data!r}")
        if not data:
            break

        for photo in data:
            photos.append({
                "id": photo.get("id"),
                "filename": photo.get("image_filename"),
                "url": photo.get("image_url_watermarked"),
                "width": photo.get("width"),
                "height": photo.get("height"),
            })

        total = int(headers.get("x-total", "0") or "0")
        print(f"page {page}: {len(data)} photos; total so far {len(photos)} / {total or '?'}")
        if total and len(photos) >= total:
            break
        page += 1

    seen: dict[str, int] = {}
    for photo in photos:
        name = photo["filename"] or f"{photo['id']}.jpg"
        seen[name] = seen.get(name, -1) + 1
        if seen[name]:
            stem, dot, suffix = name.rpartition(".")
            photo["download_filename"] = f"{stem}__dup{seen[name]}.{suffix}" if dot else f"{name}__dup{seen[name]}"
        else:
            photo["download_filename"] = name

    manifest = {
        "gallery": gallery,
        "job": {key: job.get(key) for key in ["id", "name", "date", "created_at", "opened_at", "last_published_at", "updated_at", "job_status"]},
        "fetched_at": datetime.now(timezone.utc).isoformat(),
        "count": len(photos),
        "photos": photos,
    }

    out = Path(f"{gallery}-manifest.json")
    out.write_text(json.dumps(manifest, indent=2))
    print(json.dumps({"manifest": str(out), "count": len(photos)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

