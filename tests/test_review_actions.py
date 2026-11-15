"""Approve and Unpublish update the site data; Save edits never does."""
import json
from pathlib import Path

import pandas as pd
import pytest

from src import review_actions
from src.course_store import (
    GLOSSARY_COLUMNS,
    LESSON_COLUMNS,
    MODULE_COLUMNS,
    load_lessons,
    save_lesson_edit,
)
from src.export_approved import ExportError, export_approved
from src.review_actions import approve_and_export, site_message, unpublish_and_export


def _row(columns, **values):
    row = {c: "" for c in columns}
    row.update(values)
    return row


def _write(tmp_path: Path, modules, lessons) -> Path:
    pd.DataFrame(modules, columns=MODULE_COLUMNS).to_csv(
        tmp_path / "modules.csv", index=False, encoding="utf-8-sig"
    )
    pd.DataFrame(lessons, columns=LESSON_COLUMNS).to_csv(
        tmp_path / "course.csv", index=False, encoding="utf-8-sig"
    )
    pd.DataFrame(columns=GLOSSARY_COLUMNS).to_csv(
        tmp_path / "glossary.csv", index=False, encoding="utf-8-sig"
    )
    return tmp_path


def _module():
    return _row(
        MODULE_COLUMNS,
        module_id="m1", module_order="1", module_en="Module One",
        module_lug_approved="MODULE_NAME", status="approved",
    )


def _draft_lesson():
    return _row(
        LESSON_COLUMNS,
        lesson_id="l1", module_id="m1", lesson_order="1", title_en="One",
        title_lug_draft="DRAFT_TITLE", title_lug_edited="WORKING_TITLE",
        text_en="English one", draft_lug="DRAFT_TEXT",
        edited_lug="WORKING_TEXT", status="draft",
    )


def _approved_lesson():
    return _row(
        LESSON_COLUMNS,
        lesson_id="l1", module_id="m1", lesson_order="1", title_en="One",
        title_lug_draft="DRAFT_TITLE",
        title_lug_approved="APPROVED_TITLE",
        text_en="English one", draft_lug="DRAFT_TEXT",
        edited_lug="APPROVED_TEXT", approved_lug="APPROVED_TEXT",
        status="approved",
    )


def _site(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def test_approve_exports_the_working_copy(tmp_path):
    _write(tmp_path, [_module()], [_draft_lesson()])
    output = tmp_path / "site.json"

    result = approve_and_export("l1", output_path=output, content_dir=tmp_path)

    assert result == {"ok": True, "lessons": 1, "error": None}
    lesson = _site(output)["modules"][0]["lessons"][0]
    assert lesson["versions"]["lug"]["text"] == "WORKING_TEXT"
    assert lesson["versions"]["lug"]["title"] == "WORKING_TITLE"
    stored = load_lessons(content_dir=tmp_path).iloc[0]
    assert stored["status"] == "approved"
    assert stored["approved_lug"] == "WORKING_TEXT"
    assert site_message(1) == "Site data updated: 1 lesson live."


def test_unpublish_hides_the_lesson_and_exports(tmp_path):
    _write(tmp_path, [_module()], [_approved_lesson()])
    output = tmp_path / "site.json"
    assert export_approved(output_path=output, content_dir=tmp_path) == 1

    result = unpublish_and_export("l1", output_path=output, content_dir=tmp_path)

    assert result == {"ok": True, "lessons": 0, "error": None}
    assert _site(output)["modules"] == []
    stored = load_lessons(content_dir=tmp_path).iloc[0]
    assert stored["status"] == "draft"
    assert stored["approved_lug"] == "APPROVED_TEXT"
    assert site_message(0) == "Site data updated: 0 lessons live."


def test_save_edits_never_exports(tmp_path):
    _write(tmp_path, [_module()], [_approved_lesson()])
    output = tmp_path / "site.json"
    export_approved(output_path=output, content_dir=tmp_path)
    before = output.read_bytes()

    save_lesson_edit(
        "l1", "NEW_WORKING", "NEW_WORKING_TITLE", content_dir=tmp_path
    )

    assert output.read_bytes() == before
    stored = load_lessons(content_dir=tmp_path).iloc[0]
    assert stored["edited_lug"] == "NEW_WORKING"
    assert stored["approved_lug"] == "APPROVED_TEXT"
    assert stored["status"] == "approved"


def test_failed_export_keeps_the_approval(tmp_path, monkeypatch):
    _write(tmp_path, [_module()], [_draft_lesson()])
    output = tmp_path / "site.json"
    output.write_text('{"old": true}', encoding="utf-8")

    def broken_export(**kwargs):
        raise ExportError("the disk is full")

    monkeypatch.setattr(review_actions, "export_approved", broken_export)

    result = approve_and_export("l1", output_path=output, content_dir=tmp_path)

    assert result["ok"] is False
    assert result["lessons"] is None
    assert "python -m src.export_approved" in result["error"]
    assert "approved" in result["error"]
    stored = load_lessons(content_dir=tmp_path).iloc[0]
    assert stored["status"] == "approved"
    assert stored["approved_lug"] == "WORKING_TEXT"
    assert output.read_text(encoding="utf-8") == '{"old": true}'

    monkeypatch.undo()
    assert export_approved(output_path=output, content_dir=tmp_path) == 1
    assert _site(output)["modules"][0]["lessons"]


def test_site_message_plural():
    assert site_message(6) == "Site data updated: 6 lessons live."
