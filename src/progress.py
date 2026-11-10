"""Learner progress for Soma, kept in a small JSON file on this device.

A missing, unreadable or wrongly shaped file means "no progress yet" — the app
never shows an error screen because of it.
"""
from __future__ import annotations

import json
import os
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


def save(completed, last_module: str = "", path: Path = PROGRESS_PATH) -> None:
    """Write progress through a temporary file, so a crash cannot leave half a file."""
    path = Path(path)
    data = {
        "completed": sorted({lesson_id for lesson_id in completed if lesson_id}),
        "last_module": last_module or "",
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, path)


def clear(path: Path = PROGRESS_PATH) -> None:
    try:
        Path(path).unlink()
    except FileNotFoundError:
        pass
