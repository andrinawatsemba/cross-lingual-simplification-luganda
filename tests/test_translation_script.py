"""The translator script never loads a model here and never overwrites Andy's work."""
import sys
from pathlib import Path

import pandas as pd

from src import translate_course
from src.course_store import (
    LESSON_COLUMNS,
    MODULE_COLUMNS,
    load_lessons,
    load_modules,
)


class FakeTranslator:
    def __init__(self):
        self.seen = []

    def translate(self, text: str) -> str:
        self.seen.append(text)
        return f"FAKE {text}"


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
        _module(module_id="M1", module_order="1", module_en="Module One",
                module_lug_edited="MY MODULE", module_lug_approved="APPROVED MODULE",
                status="approved"),
        _module(module_id="M2", module_order="2", module_en="Module Two",
                module_lug_draft="EXISTING MODULE DRAFT", status="draft"),
    ]
    lessons = [
        _lesson(lesson_id="L1", module_id="M1", lesson_order="1", title_en="Title One",
                title_lug_edited="MY TITLE", title_lug_approved="APPROVED TITLE",
                text_en="English one.", edited_lug="MY TEXT", approved_lug="APPROVED TEXT",
                status="approved", reviewed_at="2026-11-10"),
        _lesson(lesson_id="L2", module_id="M1", lesson_order="2", title_en="Title Two",
                title_lug_draft="EXISTING TITLE DRAFT", text_en="English two.",
                draft_lug="EXISTING TEXT DRAFT", status="draft"),
    ]
    return _write(tmp_path, modules, lessons)


def test_importing_the_script_does_not_load_a_model():
    assert "torch" not in sys.modules
    assert "transformers" not in sys.modules


def test_only_empty_draft_cells_are_filled(tmp_path):
    content = _content(tmp_path)
    lessons = load_lessons(content)
    modules = load_modules(content)
    fake = FakeTranslator()

    filled_lessons, filled_modules, count = translate_course.fill_empty_drafts(
        lessons, modules, fake.translate
    )

    assert count == 3
    assert fake.seen == ["English one.", "Title One", "Module One"]
    assert filled_lessons.set_index("lesson_id").loc["L1", "draft_lug"] == "FAKE English one."
    assert filled_lessons.set_index("lesson_id").loc["L1", "title_lug_draft"] == "FAKE Title One"
    assert filled_lessons.set_index("lesson_id").loc["L2", "draft_lug"] == "EXISTING TEXT DRAFT"
    assert filled_lessons.set_index("lesson_id").loc["L2", "title_lug_draft"] == "EXISTING TITLE DRAFT"
    assert filled_modules.set_index("module_id").loc["M1", "module_lug_draft"] == "FAKE Module One"
    assert filled_modules.set_index("module_id").loc["M2", "module_lug_draft"] == "EXISTING MODULE DRAFT"

    kept = filled_lessons.set_index("lesson_id").loc["L1"]
    assert kept["edited_lug"] == "MY TEXT"
    assert kept["approved_lug"] == "APPROVED TEXT"
    assert kept["title_lug_edited"] == "MY TITLE"
    assert kept["title_lug_approved"] == "APPROVED TITLE"
    assert kept["status"] == "approved"
    assert kept["reviewed_at"] == "2026-11-10"
    module = filled_modules.set_index("module_id").loc["M1"]
    assert module["module_lug_edited"] == "MY MODULE"
    assert module["module_lug_approved"] == "APPROVED MODULE"
    assert module["status"] == "approved"


def test_main_writes_the_filled_cells_and_keeps_the_columns(tmp_path, monkeypatch, capsys):
    content = _content(tmp_path)
    monkeypatch.setattr(translate_course, "build_translator", lambda model: FakeTranslator())

    translate_course.main(["--model", "base", "--content-dir", str(content)])

    lessons = load_lessons(content)
    modules = load_modules(content)
    assert list(lessons.columns) == LESSON_COLUMNS
    assert list(modules.columns) == MODULE_COLUMNS
    assert lessons.set_index("lesson_id").loc["L1", "draft_lug"] == "FAKE English one."
    assert lessons.set_index("lesson_id").loc["L1", "approved_lug"] == "APPROVED TEXT"
    assert lessons.set_index("lesson_id").loc["L1", "status"] == "approved"
    assert modules.set_index("module_id").loc["M1", "module_lug_draft"] == "FAKE Module One"
    assert "Filled 3 empty draft cell" in capsys.readouterr().out


def test_nothing_to_do_does_not_touch_the_files(tmp_path, monkeypatch):
    modules = [
        _module(module_id="M1", module_order="1", module_en="One",
                module_lug_draft="DRAFT", status="draft")
    ]
    lessons = [
        _lesson(lesson_id="L1", module_id="M1", lesson_order="1", title_en="Title",
                title_lug_draft="DRAFT", text_en="English.", draft_lug="DRAFT", status="draft")
    ]
    content = _write(tmp_path, modules, lessons)
    before = (content / "course.csv").read_bytes()
    monkeypatch.setattr(
        translate_course, "build_translator",
        lambda model: (_ for _ in ()).throw(AssertionError("model should not load")),
    )

    translate_course.main(["--model", "base", "--content-dir", str(content)])

    assert (content / "course.csv").read_bytes() == before
