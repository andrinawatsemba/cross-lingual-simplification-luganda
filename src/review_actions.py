"""Publish actions for the review page: save the decision, then update the site.

A failed export never rolls back the decision. The CSV keeps Andy's approval or
unpublish, and the site keeps the last good export until the manual command runs.
"""
from __future__ import annotations

from pathlib import Path
from typing import Callable

from src.course_store import (
    CONTENT_DIR,
    ContentError,
    approve_lesson,
    approve_term,
    unpublish_lesson,
    unpublish_term,
)
from src.export_approved import DEFAULT_OUTPUT, ExportError, export_approved

MANUAL_COMMAND = "python -m src.export_approved"


def site_message(lessons: int) -> str:
    noun = "lesson" if lessons == 1 else "lessons"
    return f"Site data updated: {lessons} {noun} live."


def term_message(action: str, lessons: int) -> str:
    noun = "lesson" if lessons == 1 else "lessons"
    return f"Term {action}. Site data updated: {lessons} {noun} live."


def _run(
    record_id: str,
    decide: Callable[..., None],
    decision_saved: str,
    output_path: Path,
    content_dir: Path,
) -> dict:
    try:
        decide(record_id, content_dir=content_dir)
    except (ContentError, OSError) as exc:
        return {"ok": False, "lessons": None, "error": f"Could not save the decision: {exc}"}

    try:
        lessons = export_approved(output_path=output_path, content_dir=content_dir)
    except (ContentError, ExportError, OSError) as exc:
        return {
            "ok": False,
            "lessons": None,
            "error": (
                f"{decision_saved}, but the site data did not update: {exc} "
                f"Run {MANUAL_COMMAND}."
            ),
        }
    return {"ok": True, "lessons": lessons, "error": None}


def approve_and_export(
    lesson_id: str,
    output_path: Path = DEFAULT_OUTPUT,
    content_dir: Path = CONTENT_DIR,
) -> dict:
    return _run(
        lesson_id, approve_lesson, "The lesson was approved",
        output_path, content_dir,
    )


def unpublish_and_export(
    lesson_id: str,
    output_path: Path = DEFAULT_OUTPUT,
    content_dir: Path = CONTENT_DIR,
) -> dict:
    return _run(
        lesson_id, unpublish_lesson, "The lesson was unpublished",
        output_path, content_dir,
    )


def approve_term_and_export(
    term_id: str,
    output_path: Path = DEFAULT_OUTPUT,
    content_dir: Path = CONTENT_DIR,
) -> dict:
    return _run(
        term_id, approve_term, "The term was approved",
        output_path, content_dir,
    )


def unpublish_term_and_export(
    term_id: str,
    output_path: Path = DEFAULT_OUTPUT,
    content_dir: Path = CONTENT_DIR,
) -> dict:
    return _run(
        term_id, unpublish_term, "The term was unpublished",
        output_path, content_dir,
    )
