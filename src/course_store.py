"""Soma's content store.

Two CSVs hold all content: one row per module and one row per lesson. Every Luganda
field a learner can see has three stages — the NLLB draft, Andy's working copy, and the
approved text. The learner view in this file selects approved rows and approved fields
only, so a draft cannot reach a learner through this code path.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CONTENT_DIR = ROOT / "content"

MODULE_COLUMNS = [
    "module_id", "module_order", "module_en",
    "module_lug_draft", "module_lug_edited", "module_lug_approved", "status",
]

LESSON_COLUMNS = [
    "lesson_id", "module_id", "lesson_order",
    "title_en", "title_lug_draft", "title_lug_edited", "title_lug_approved",
    "text_en", "draft_lug", "edited_lug", "approved_lug",
    "status", "key_terms", "reviewed_at",
]

LEARNER_MODULE_FIELDS = ["module_id", "module_order", "module_en", "module_lug_approved"]
LEARNER_LESSON_FIELDS = [
    "lesson_id", "module_id", "lesson_order",
    "title_en", "title_lug_approved", "text_en", "approved_lug", "key_terms",
]


class ContentError(RuntimeError):
    """A content CSV is missing or lacks an expected column."""


def _read(path: Path, columns: list[str]) -> pd.DataFrame:
    if not path.exists():
        raise ContentError(f"Missing content file: {path}")
    df = pd.read_csv(path, dtype=str, keep_default_na=False)
    missing = [c for c in columns if c not in df.columns]
    if missing:
        raise ContentError(f"{path.name} is missing column(s): {', '.join(missing)}")
    return df


def load_modules(content_dir: Path = CONTENT_DIR) -> pd.DataFrame:
    return _read(Path(content_dir) / "modules.csv", MODULE_COLUMNS)


def load_lessons(content_dir: Path = CONTENT_DIR) -> pd.DataFrame:
    return _read(Path(content_dir) / "course.csv", LESSON_COLUMNS)


def _is_approved(column: pd.Series) -> pd.Series:
    return column.fillna("").str.strip().str.lower() == "approved"


def _as_order(column: pd.Series) -> pd.Series:
    return pd.to_numeric(column, errors="coerce").fillna(0).astype(int)


def learner_lessons(module_id: str | None = None, content_dir: Path = CONTENT_DIR) -> pd.DataFrame:
    lessons = load_lessons(content_dir)
    visible = _is_approved(lessons["status"]) & (lessons["approved_lug"].str.strip() != "")
    lessons = lessons[visible]
    if module_id is not None:
        lessons = lessons[lessons["module_id"] == module_id]
    out = lessons[LEARNER_LESSON_FIELDS].copy()
    out["lesson_order"] = _as_order(out["lesson_order"])
    return out.sort_values(["lesson_order", "lesson_id"]).reset_index(drop=True)


def learner_modules(content_dir: Path = CONTENT_DIR) -> pd.DataFrame:
    modules = load_modules(content_dir)
    visible_ids = set(learner_lessons(content_dir=content_dir)["module_id"])
    visible = (
        _is_approved(modules["status"])
        & (modules["module_lug_approved"].str.strip() != "")
        & modules["module_id"].isin(visible_ids)
    )
    out = modules[visible][LEARNER_MODULE_FIELDS].copy()
    out["module_order"] = _as_order(out["module_order"])
    return out.sort_values("module_order").reset_index(drop=True)
