#!/usr/bin/env python3
"""Resolve a PhotoDay gallery code to its job metadata."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from photoday_api import api_get_json


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python3 scripts/resolve_gallery.py IHSGRAD26", file=sys.stderr)
        return 2

    gallery = sys.argv[1].strip()
    url = f"https://my.photoday.com/prod/jobs/resolve_by?gallery_path={gallery}"
    job, _headers = api_get_json(url)

    out = Path(f"{gallery}-job.json")
    out.write_text(json.dumps(job, indent=2))
    print(json.dumps({
        "gallery": gallery,
        "job_file": str(out),
        "id": job.get("id") if isinstance(job, dict) else None,
        "name": job.get("name") if isinstance(job, dict) else None,
        "job_status": job.get("job_status") if isinstance(job, dict) else None,
        "opened_at": job.get("opened_at") if isinstance(job, dict) else None,
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

