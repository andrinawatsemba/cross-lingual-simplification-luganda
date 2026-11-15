"""Soma's content store.

Two CSVs hold all content: one row per module and one row per lesson. Every Luganda
field a learner can see has three stages — the NLLB draft, Andy's working copy, and the
approved text. The learner view in this file selects approved rows and approved fields
only, so a draft cannot reach a learner through this code path.
"""
from __future__ import annotations

import os
from datetime import date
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

GLOSSARY_COLUMNS = [
    "term_id", "term_en", "explain_en", "handling",
    "term_lug_draft", "term_lug_edited", "term_lug_approved",
    "explain_lug_draft", "explain_lug_edited", "explain_lug_approved",
    "status", "reviewed_at",
]

GLOSSARY_HANDLINGS = ("translated", "kept_english", "kept_english_with_hint")

LEARNER_TERM_FIELDS = [
    "term_id", "term_en", "explain_en", "handling",
    "term_lug_approved", "explain_lug_approved",
]


class ContentError(RuntimeError):
    """A content CSV is missing or lacks an expected column."""


def _read(path: Path, columns: list[str]) -> pd.DataFrame:
    if not path.exists():
        raise ContentError(f"Missing content file: {path}")
    df = pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    missing = [c for c in columns if c not in df.columns]
    if missing:
        raise ContentError(f"{path.name} is missing column(s): {', '.join(missing)}")
    return df


def load_modules(content_dir: Path = CONTENT_DIR) -> pd.DataFrame:
    return _read(Path(content_dir) / "modules.csv", MODULE_COLUMNS)


def load_lessons(content_dir: Path = CONTENT_DIR) -> pd.DataFrame:
    return _read(Path(content_dir) / "course.csv", LESSON_COLUMNS)


def load_glossary_terms(content_dir: Path = CONTENT_DIR) -> pd.DataFrame:
    return _read(Path(content_dir) / "glossary.csv", GLOSSARY_COLUMNS)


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


def learner_terms(content_dir: Path = CONTENT_DIR) -> pd.DataFrame:
    """Approved terms whose Luganda form and explanation are both approved."""
    terms = load_glossary_terms(content_dir)
    visible = (
        _is_approved(terms["status"])
        & (terms["term_lug_approved"].str.strip() != "")
        & (terms["explain_lug_approved"].str.strip() != "")
    )
    out = terms[visible][LEARNER_TERM_FIELDS].copy()
    return out.sort_values("term_en").reset_index(drop=True)


def review_rows(content_dir: Path = CONTENT_DIR) -> pd.DataFrame:
    """Every lesson for the review page, grouped by module with drafts first."""
    modules = load_modules(content_dir)[["module_id", "module_order", "module_en"]]
    rows = load_lessons(content_dir).merge(modules, on="module_id", how="left")
    rows["module_en"] = rows["module_en"].fillna("")
    rows["module_order"] = _as_order(rows["module_order"])
    rows["lesson_order"] = _as_order(rows["lesson_order"])
    rows["_draft_first"] = _is_approved(rows["status"]).map({True: 1, False: 0})
    return (
        rows.sort_values(["module_order", "_draft_first", "lesson_order"])
        .drop(columns="_draft_first")
        .reset_index(drop=True)
    )


def _write(df: pd.DataFrame, path: Path, columns: list[str]) -> None:
    """Write through a temporary file so a crash cannot leave a half-written CSV."""
    tmp = path.with_suffix(path.suffix + ".tmp")
    df[columns].to_csv(tmp, index=False)
    os.replace(tmp, path)


def write_lessons(lessons: pd.DataFrame, content_dir: Path = CONTENT_DIR) -> None:
    _write(lessons, Path(content_dir) / "course.csv", LESSON_COLUMNS)


def write_modules(modules: pd.DataFrame, content_dir: Path = CONTENT_DIR) -> None:
    _write(modules, Path(content_dir) / "modules.csv", MODULE_COLUMNS)


def write_glossary_terms(terms: pd.DataFrame, content_dir: Path = CONTENT_DIR) -> None:
    _write(terms, Path(content_dir) / "glossary.csv", GLOSSARY_COLUMNS)


def _update_lesson(lesson_id: str, updates: dict, content_dir: Path) -> None:
    path = Path(content_dir) / "course.csv"
    lessons = load_lessons(content_dir)
    mask = lessons["lesson_id"] == lesson_id
    if not mask.any():
        raise ContentError(f"Unknown lesson id: {lesson_id}")
    for column, value in updates.items():
        lessons.loc[mask, column] = value
    _write(lessons, path, LESSON_COLUMNS)


def save_lesson_edit(
    lesson_id: str,
    edited_lug: str,
    title_lug_edited: str,
    content_dir: Path = CONTENT_DIR,
) -> None:
    """Store Andy's working copy. The NLLB draft and approved fields are untouched."""
    _update_lesson(
        lesson_id,
        {"edited_lug": edited_lug, "title_lug_edited": title_lug_edited},
        content_dir,
    )


def approve_lesson(lesson_id: str, content_dir: Path = CONTENT_DIR) -> None:
    """Publish Andy's working copy. Only this function sets a lesson to approved."""
    lessons = load_lessons(content_dir)
    row = lessons[lessons["lesson_id"] == lesson_id]
    if row.empty:
        raise ContentError(f"Unknown lesson id: {lesson_id}")
    if not row.iloc[0]["edited_lug"].strip():
        raise ContentError("Save your Luganda text before approving the lesson.")
    _update_lesson(
        lesson_id,
        {
            "approved_lug": row.iloc[0]["edited_lug"],
            "title_lug_approved": row.iloc[0]["title_lug_edited"],
            "status": "approved",
            "reviewed_at": date.today().isoformat(),
        },
        content_dir,
    )


def _update_module(module_id: str, updates: dict, content_dir: Path) -> None:
    path = Path(content_dir) / "modules.csv"
    modules = load_modules(content_dir)
    mask = modules["module_id"] == module_id
    if not mask.any():
        raise ContentError(f"Unknown module id: {module_id}")
    for column, value in updates.items():
        modules.loc[mask, column] = value
    _write(modules, path, MODULE_COLUMNS)


def save_module_edit(
    module_id: str,
    module_lug_edited: str,
    content_dir: Path = CONTENT_DIR,
) -> None:
    """Store Andy's working copy of a module name."""
    _update_module(module_id, {"module_lug_edited": module_lug_edited}, content_dir)


def approve_module(module_id: str, content_dir: Path = CONTENT_DIR) -> None:
    """Publish a module name so its approved lessons can appear to learners."""
    modules = load_modules(content_dir)
    row = modules[modules["module_id"] == module_id]
    if row.empty:
        raise ContentError(f"Unknown module id: {module_id}")
    if not row.iloc[0]["module_lug_edited"].strip():
        raise ContentError("Save the Luganda module name before approving it.")
    _update_module(
        module_id,
        {
            "module_lug_approved": row.iloc[0]["module_lug_edited"],
            "status": "approved",
        },
        content_dir,
    )


def unpublish_lesson(lesson_id: str, content_dir: Path = CONTENT_DIR) -> None:
    """Hide a lesson from learners immediately. The approved text is kept."""
    _update_lesson(lesson_id, {"status": "draft"}, content_dir)


def reset_lesson_to_draft(lesson_id: str, content_dir: Path = CONTENT_DIR) -> None:
    """Clear Andy's working copy so the editor shows the NLLB draft again."""
    _update_lesson(lesson_id, {"edited_lug": "", "title_lug_edited": ""}, content_dir)


def reset_module_to_draft(module_id: str, content_dir: Path = CONTENT_DIR) -> None:
    """Clear Andy's working copy of a module name."""
    _update_module(module_id, {"module_lug_edited": ""}, content_dir)


def _update_term(term_id: str, updates: dict, content_dir: Path) -> None:
    path = Path(content_dir) / "glossary.csv"
    terms = load_glossary_terms(content_dir)
    mask = terms["term_id"] == term_id
    if not mask.any():
        raise ContentError(f"Unknown term id: {term_id}")
    for column, value in updates.items():
        terms.loc[mask, column] = value
    _write(terms, path, GLOSSARY_COLUMNS)


def save_term_edit(
    term_id: str,
    handling: str,
    term_lug_edited: str,
    explain_lug_edited: str,
    content_dir: Path = CONTENT_DIR,
) -> None:
    """Store Andy's working copy of a glossary entry. Nothing is published."""
    _update_term(
        term_id,
        {
            "handling": handling,
            "term_lug_edited": term_lug_edited,
            "explain_lug_edited": explain_lug_edited,
        },
        content_dir,
    )


def approve_term(term_id: str, content_dir: Path = CONTENT_DIR) -> None:
    """Publish both Luganda sides of a term. Only this function approves a term."""
    terms = load_glossary_terms(content_dir)
    row = terms[terms["term_id"] == term_id]
    if row.empty:
        raise ContentError(f"Unknown term id: {term_id}")
    entry = row.iloc[0]
    if str(entry["handling"]).strip() not in GLOSSARY_HANDLINGS:
        raise ContentError("Choose how this term is handled before approving it.")
    if not entry["term_lug_edited"].strip():
        raise ContentError("Save the Luganda term before approving it.")
    if not entry["explain_lug_edited"].strip():
        raise ContentError("Save the Luganda explanation before approving it.")
    _update_term(
        term_id,
        {
            "term_lug_approved": entry["term_lug_edited"],
            "explain_lug_approved": entry["explain_lug_edited"],
            "status": "approved",
            "reviewed_at": date.today().isoformat(),
        },
        content_dir,
    )


def unpublish_term(term_id: str, content_dir: Path = CONTENT_DIR) -> None:
    """Hide a term from learners. The approved Luganda is kept."""
    _update_term(term_id, {"status": "draft"}, content_dir)


def lesson_status(row) -> str:
    """Draft, Approved, or Approved, edited since (working copy differs)."""
    if str(row["status"]).strip().lower() != "approved":
        return "Draft"
    text_changed = bool(row["edited_lug"].strip()) and row["edited_lug"] != row["approved_lug"]
    title_changed = (
        bool(row["title_lug_edited"].strip())
        and row["title_lug_edited"] != row["title_lug_approved"]
    )
    return "Approved, edited since" if text_changed or title_changed else "Approved"


def term_status(row) -> str:
    """Draft, Approved, or Approved, edited since (either working copy differs)."""
    if str(row["status"]).strip().lower() != "approved":
        return "Draft"
    term_changed = (
        bool(row["term_lug_edited"].strip())
        and row["term_lug_edited"] != row["term_lug_approved"]
    )
    explain_changed = (
        bool(row["explain_lug_edited"].strip())
        and row["explain_lug_edited"] != row["explain_lug_approved"]
    )
    return "Approved, edited since" if term_changed or explain_changed else "Approved"
