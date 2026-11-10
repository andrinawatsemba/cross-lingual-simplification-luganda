"""Review and approval flow: a working copy is saved, then published only on approve."""
from pathlib import Path

import pandas as pd
import pytest

from src.course_store import (
    LESSON_COLUMNS,
    MODULE_COLUMNS,
    ContentError,
    approve_lesson,
    approve_module,
    learner_lessons,
    learner_modules,
    lesson_status,
    load_lessons,
    load_modules,
    reset_lesson_to_draft,
    reset_module_to_draft,
    review_rows,
    save_lesson_edit,
    save_module_edit,
    unpublish_lesson,
)


def _row(columns, **values):
    row = {c: "" for c in columns}
    row.update(values)
    return row


def _module(**values):
    return _row(MODULE_COLUMNS, **values)


def _lesson(**values):
    return _row(LESSON_COLUMNS, **values)


def _write(tmp_path: Path, modules, lessons) -> Path:
    pd.DataFrame(modules, columns=MODULE_COLUMNS).to_csv(tmp_path / "modules.csv", index=False)
    pd.DataFrame(lessons, columns=LESSON_COLUMNS).to_csv(tmp_path / "course.csv", index=False)
    return tmp_path


def _content(tmp_path: Path) -> Path:
    modules = [
        _module(module_id="m1", module_order="1", module_en="Module One",
                module_lug_approved="NAME_ONE", status="approved")
    ]
    lessons = [
        _lesson(lesson_id="l1", module_id="m1", lesson_order="2", title_en="Lesson One",
                title_lug_draft="TITLE_DRAFT_1", text_en="English one",
                draft_lug="DRAFT_TEXT_1", status="draft"),
        _lesson(lesson_id="l2", module_id="m1", lesson_order="1", title_en="Lesson Two",
                title_lug_draft="TITLE_DRAFT_2", title_lug_edited="TITLE_WORK_2",
                title_lug_approved="TITLE_APPROVED_2", text_en="English two",
                draft_lug="DRAFT_TEXT_2", edited_lug="WORK_TEXT_2",
                approved_lug="APPROVED_TEXT_2", status="approved"),
        _lesson(lesson_id="l3", module_id="m1", lesson_order="3", title_en="Lesson Three",
                title_lug_draft="TITLE_DRAFT_3", text_en="English three",
                draft_lug="DRAFT_TEXT_3", status="draft"),
    ]
    return _write(tmp_path, modules, lessons)


def test_save_edits_keeps_draft_and_approval_untouched(tmp_path):
    content = _content(tmp_path)

    save_lesson_edit("l1", "WORKING_TEXT_1", "WORKING_TITLE_1", content_dir=content)

    row = load_lessons(content).set_index("lesson_id").loc["l1"]
    assert row["edited_lug"] == "WORKING_TEXT_1"
    assert row["title_lug_edited"] == "WORKING_TITLE_1"
    assert row["draft_lug"] == "DRAFT_TEXT_1"
    assert row["approved_lug"] == ""
    assert row["status"] == "draft"
    assert learner_lessons(content_dir=content)["lesson_id"].tolist() == ["l2"]


def test_approve_publishes_the_working_copy(tmp_path):
    content = _content(tmp_path)
    save_lesson_edit("l1", "WORKING_TEXT_1", "WORKING_TITLE_1", content_dir=content)

    approve_lesson("l1", content_dir=content)

    row = load_lessons(content).set_index("lesson_id").loc["l1"]
    assert row["approved_lug"] == "WORKING_TEXT_1"
    assert row["title_lug_approved"] == "WORKING_TITLE_1"
    assert row["status"] == "approved"
    assert row["reviewed_at"]
    assert row["draft_lug"] == "DRAFT_TEXT_1"
    assert "l1" in learner_lessons(content_dir=content)["lesson_id"].tolist()


def test_approve_without_a_working_copy_is_refused(tmp_path):
    content = _content(tmp_path)

    with pytest.raises(ContentError):
        approve_lesson("l1", content_dir=content)


def test_review_rows_list_drafts_first_within_the_module(tmp_path):
    content = _content(tmp_path)

    assert review_rows(content_dir=content)["lesson_id"].tolist() == ["l1", "l3", "l2"]


def test_unknown_lesson_is_refused(tmp_path):
    content = _content(tmp_path)

    with pytest.raises(ContentError):
        save_lesson_edit("missing", "TEXT", "TITLE", content_dir=content)


def test_module_name_is_saved_then_published(tmp_path):
    modules = [
        _module(module_id="m1", module_order="1", module_en="Module One",
                module_lug_draft="MODULE_DRAFT_NAME", status="draft")
    ]
    lessons = [
        _lesson(lesson_id="l1", module_id="m1", lesson_order="1", title_en="One",
                title_lug_approved="TITLE_1", text_en="English one",
                approved_lug="APPROVED_TEXT_1", status="approved")
    ]
    content = _write(tmp_path, modules, lessons)
    assert learner_modules(content_dir=content).empty

    save_module_edit("m1", "MODULE_WORKING_NAME", content_dir=content)

    saved = load_modules(content).set_index("module_id").loc["m1"]
    assert saved["module_lug_edited"] == "MODULE_WORKING_NAME"
    assert saved["module_lug_approved"] == ""
    assert saved["status"] == "draft"
    assert learner_modules(content_dir=content).empty

    approve_module("m1", content_dir=content)

    approved = load_modules(content).set_index("module_id").loc["m1"]
    assert approved["module_lug_approved"] == "MODULE_WORKING_NAME"
    assert approved["module_lug_draft"] == "MODULE_DRAFT_NAME"
    assert approved["status"] == "approved"
    assert learner_modules(content_dir=content)["module_id"].tolist() == ["m1"]


def test_approving_a_module_without_a_working_name_is_refused(tmp_path):
    modules = [_module(module_id="m1", module_order="1", module_en="One",
                       module_lug_draft="MODULE_DRAFT_NAME", status="draft")]
    content = _write(tmp_path, modules, [])

    with pytest.raises(ContentError):
        approve_module("m1", content_dir=content)


def test_unpublish_hides_the_lesson_but_keeps_the_approved_text(tmp_path):
    content = _content(tmp_path)

    unpublish_lesson("l2", content_dir=content)

    row = load_lessons(content).set_index("lesson_id").loc["l2"]
    assert row["status"] == "draft"
    assert row["approved_lug"] == "APPROVED_TEXT_2"
    assert "l2" not in learner_lessons(content_dir=content)["lesson_id"].tolist()


def test_reset_lesson_clears_only_the_working_copy(tmp_path):
    content = _content(tmp_path)
    save_lesson_edit("l1", "WORKING_TEXT_1", "WORKING_TITLE_1", content_dir=content)

    reset_lesson_to_draft("l1", content_dir=content)

    row = load_lessons(content).set_index("lesson_id").loc["l1"]
    assert row["edited_lug"] == ""
    assert row["title_lug_edited"] == ""
    assert row["draft_lug"] == "DRAFT_TEXT_1"
    assert row["status"] == "draft"


def test_reset_module_clears_the_working_name(tmp_path):
    content = _content(tmp_path)
    save_module_edit("m1", "MODULE_WORKING_NAME", content_dir=content)

    reset_module_to_draft("m1", content_dir=content)

    row = load_modules(content).set_index("module_id").loc["m1"]
    assert row["module_lug_edited"] == ""
    assert row["module_lug_approved"] == "NAME_ONE"


def test_lesson_status_labels():
    base = {
        "status": "approved",
        "edited_lug": "SAME TEXT",
        "approved_lug": "SAME TEXT",
        "title_lug_edited": "SAME TITLE",
        "title_lug_approved": "SAME TITLE",
    }

    assert lesson_status(base) == "Approved"
    assert lesson_status({**base, "status": "draft"}) == "Draft"
    assert lesson_status({**base, "edited_lug": "CHANGED TEXT"}) == "Approved, edited since"
    assert lesson_status({**base, "title_lug_edited": "CHANGED TITLE"}) == "Approved, edited since"
