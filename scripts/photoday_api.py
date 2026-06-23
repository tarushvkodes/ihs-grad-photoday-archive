#!/usr/bin/env python3
"""Small helpers for PhotoDay's public gallery JSON API."""

from __future__ import annotations

import json
import uuid
from urllib.request import Request, urlopen

APP_HASH = "ae659ed0f3e3267fd9c4bf352ea6ebf5b40614d8"


def api_headers() -> dict[str, str]:
    return {
        "Accept": "application/json",
        "Content-Type": "application/json",
        "Photoday-Client": "Galleries-Web4",
        "X-App-Hash": APP_HASH,
        "Session-Hash": str(uuid.uuid4()).upper(),
        "User-Agent": "Mozilla/5.0 PhotoDay archival script",
    }


def api_get_json(url: str) -> tuple[object, dict[str, str]]:
    req = Request(url, headers=api_headers())
    with urlopen(req, timeout=60) as response:
        data = json.loads(response.read().decode("utf-8"))
        headers = {key.lower(): value for key, value in response.headers.items()}
        return data, headers

