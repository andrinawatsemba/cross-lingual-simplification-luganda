"""Learner progress for Soma, kept in a small JSON file on this device.

A missing, unreadable or wrongly shaped file means "no progress yet" — the app
never shows an error screen because of it.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROGRESS_PATH = ROOT / "data" / "progress.json"


def load(path: Path = PROGRESS_PATH) -> dict:
    empty = {"completed": [], "last_module": ""}
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return empty
    if not isinstance(data, dict):
        return empty
    completed = data.get("completed", [])
    if not isinstance(completed, list):
        completed = []
    last_module = data.get("last_module", "")
    return {
        "completed": [x for x in completed if isinstance(x, str) and x.strip()],
        "last_module": last_module if isinstance(last_module, str) else "",
    }
