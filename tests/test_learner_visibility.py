"""The kernel: the learner view never exposes a draft or a working copy."""
from pathlib import Path

import pandas as pd
import pytest

from src.course_store import (
    LESSON_COLUMNS,
    MODULE_COLUMNS,
    ContentError,
    learner_lessons,
    learner_modules,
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


def test_learner_view_returns_only_approved_lessons(tmp_path):
    modules = [
        _module(
            module_id="m1", module_order="1", module_en="Module One",
            module_lug_draft="MODULE_DRAFT_NAME", module_lug_edited="MODULE_WORKING_NAME",
            module_lug_approved="MODULE_APPROVED_NAME", status="approved",
        )
    ]
    lessons = [
        _lesson(
            lesson_id="l1", module_id="m1", lesson_order="1", title_en="One",
            title_lug_draft="TITLE_DRAFT", title_lug_edited="TITLE_WORKING",
            text_en="English text one", draft_lug="DRAFT_TEXT", status="draft",
        ),
        _lesson(
            lesson_id="l2", module_id="m1", lesson_order="2", title_en="Two",
            title_lug_draft="TITLE_DRAFT", title_lug_edited="TITLE_WORKING",
            title_lug_approved="TITLE_APPROVED", text_en="English text two",
            draft_lug="DRAFT_TEXT", edited_lug="WORKING_TEXT",
            approved_lug="APPROVED_TEXT", status="approved",
        ),
        _lesson(
            lesson_id="l3", module_id="m1", lesson_order="3", title_en="Three",
            title_lug_approved="TITLE_APPROVED_3", text_en="English text three",
            approved_lug="", status="approved",
        ),
    ]
    _write(tmp_path, modules, lessons)

    visible = learner_lessons(content_dir=tmp_path)
    text = " ".join(str(v) for v in visible.to_numpy().ravel())

    assert visible["lesson_id"].tolist() == ["l2"]
    assert "APPROVED_TEXT" in text
    assert "DRAFT_TEXT" not in text
    assert "WORKING_TEXT" not in text
    assert "TITLE_DRAFT" not in text
    assert "TITLE_WORKING" not in text


def test_modules_need_an_approved_name_and_an_approved_lesson(tmp_path):
    modules = [
        _module(module_id="m1", module_order="1", module_en="One",
                module_lug_approved="NAME_ONE", status="approved"),
        _module(module_id="m2", module_order="2", module_en="Two",
                module_lug_approved="NAME_TWO", status="approved"),
        _module(module_id="m3", module_order="3", module_en="Three",
                module_lug_approved="", status="approved"),
        _module(module_id="m4", module_order="4", module_en="Four",
                module_lug_approved="NAME_FOUR", status="draft"),
    ]
    lessons = [
        _lesson(lesson_id="l1", module_id="m1", lesson_order="1", title_en="One",
                title_lug_approved="T1", text_en="E1", approved_lug="A1", status="approved"),
        _lesson(lesson_id="l2", module_id="m2", lesson_order="1", title_en="Two",
                title_lug_approved="T2", text_en="E2", approved_lug="", status="draft"),
        _lesson(lesson_id="l3", module_id="m3", lesson_order="1", title_en="Three",
                title_lug_approved="T3", text_en="E3", approved_lug="A3", status="approved"),
        _lesson(lesson_id="l4", module_id="m4", lesson_order="1", title_en="Four",
                title_lug_approved="T4", text_en="E4", approved_lug="A4", status="approved"),
    ]
    _write(tmp_path, modules, lessons)

    visible = learner_modules(content_dir=tmp_path)

    assert visible["module_id"].tolist() == ["m1"]
    assert "module_lug_draft" not in visible.columns
    assert "module_lug_edited" not in visible.columns


def test_empty_content_files_give_empty_views(tmp_path):
    _write(tmp_path, [], [])

    assert learner_modules(content_dir=tmp_path).empty
    assert learner_lessons(content_dir=tmp_path).empty


def test_lessons_present_but_none_approved_gives_empty_views(tmp_path):
    modules = [
        _module(module_id="m1", module_order="1", module_en="One",
                module_lug_approved="NAME_ONE", status="approved")
    ]
    lessons = [
        _lesson(lesson_id="l1", module_id="m1", lesson_order="1", title_en="One",
                text_en="English one", draft_lug="DRAFT_TEXT", status="draft"),
        _lesson(lesson_id="l2", module_id="m1", lesson_order="2", title_en="Two",
                text_en="English two", status="draft"),
    ]
    _write(tmp_path, modules, lessons)

    assert learner_lessons(content_dir=tmp_path).empty
    assert learner_modules(content_dir=tmp_path).empty


def test_byte_order_mark_does_not_hide_the_first_column(tmp_path):
    modules = [
        _module(module_id="m1", module_order="1", module_en="One",
                module_lug_approved="NAME_ONE", status="approved")
    ]
    lessons = [
        _lesson(lesson_id="l1", module_id="m1", lesson_order="1", title_en="One",
                title_lug_approved="TITLE_1", text_en="English one",
                approved_lug="APPROVED_TEXT", status="approved")
    ]
    pd.DataFrame(modules, columns=MODULE_COLUMNS).to_csv(
        tmp_path / "modules.csv", index=False, encoding="utf-8-sig"
    )
    pd.DataFrame(lessons, columns=LESSON_COLUMNS).to_csv(
        tmp_path / "course.csv", index=False, encoding="utf-8-sig"
    )

    assert learner_lessons(content_dir=tmp_path)["lesson_id"].tolist() == ["l1"]
    assert learner_modules(content_dir=tmp_path)["module_id"].tolist() == ["m1"]


def test_missing_file_raises_content_error(tmp_path):
    with pytest.raises(ContentError):
        learner_lessons(content_dir=tmp_path)


def test_missing_column_raises_content_error(tmp_path):
    pd.DataFrame({"lesson_id": ["l1"]}).to_csv(tmp_path / "course.csv", index=False)

    with pytest.raises(ContentError):
        learner_lessons(content_dir=tmp_path)
