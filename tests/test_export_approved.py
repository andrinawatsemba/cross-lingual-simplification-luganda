"""The export carries approved versions only — the kernel, proven at the file."""
import json
from pathlib import Path

import pandas as pd
import pytest

from src.course_store import GLOSSARY_COLUMNS, LESSON_COLUMNS, MODULE_COLUMNS
from src.export_approved import DEFAULT_OUTPUT, ExportError, export_approved

ROOT = Path(__file__).resolve().parents[1]
COMMITTED = ROOT / "web" / "public" / "data" / "approved.json"


def _row(columns, **values):
    row = {c: "" for c in columns}
    row.update(values)
    return row


def _module(**values):
    return _row(MODULE_COLUMNS, **values)


def _lesson(**values):
    return _row(LESSON_COLUMNS, **values)


def _term(**values):
    return _row(GLOSSARY_COLUMNS, **values)


def _default_glossary():
    return [
        _term(
            term_id="ai", term_en="AI", explain_en="AI_EN_EXPLAIN",
            handling="kept_english", term_lug_approved="AI_LUG",
            explain_lug_approved="AI_EXPLAIN", status="approved",
        ),
        _term(
            term_id="data", term_en="data", explain_en="DATA_EN_EXPLAIN",
            handling="translated", term_lug_draft="DATA_LUG_DRAFT", status="draft",
        ),
    ]


def _write(tmp_path: Path, modules, lessons, glossary=None) -> Path:
    pd.DataFrame(modules, columns=MODULE_COLUMNS).to_csv(
        tmp_path / "modules.csv", index=False, encoding="utf-8-sig"
    )
    pd.DataFrame(lessons, columns=LESSON_COLUMNS).to_csv(
        tmp_path / "course.csv", index=False, encoding="utf-8-sig"
    )
    pd.DataFrame(
        _default_glossary() if glossary is None else glossary,
        columns=GLOSSARY_COLUMNS,
    ).to_csv(tmp_path / "glossary.csv", index=False, encoding="utf-8-sig")
    return tmp_path


def _one_module(**lesson_values):
    modules = [
        _module(
            module_id="m1", module_order="1", module_en="Module One",
            module_lug_approved="MODULE_APPROVED_NAME", status="approved",
        )
    ]
    return modules, [_lesson(module_id="m1", lesson_order="1", **lesson_values)]


def test_export_contains_approved_versions_only(tmp_path):
    modules = [
        _module(
            module_id="m1", module_order="1", module_en="Module One",
            module_lug_draft="MODULE_DRAFT_NAME", module_lug_edited="MODULE_WORKING_NAME",
            module_lug_approved="OKUZUULA bw’amagezi", status="approved",
        ),
        _module(
            module_id="m2", module_order="2", module_en="Module Two",
            module_lug_approved="MODULE_TWO_NAME", status="approved",
        ),
    ]
    lessons = [
        _lesson(
            lesson_id="l1", module_id="m1", lesson_order="1", title_en="One",
            title_lug_draft="DRAFT_TITLE", title_lug_edited="WORKING_TITLE",
            text_en="English one", draft_lug="DRAFT_TEXT", status="draft",
        ),
        _lesson(
            lesson_id="l2", module_id="m1", lesson_order="2", title_en="Two",
            title_lug_draft="DRAFT_TITLE", title_lug_edited="WORKING_TITLE",
            title_lug_approved="APPROVED_TITLE", text_en="English two",
            draft_lug="DRAFT_TEXT", edited_lug="WORKING_TEXT",
            approved_lug="APPROVED_TEXT", status="approved",
            key_terms="AI; data ;",
        ),
        _lesson(
            lesson_id="l3", module_id="m1", lesson_order="3", title_en="Three",
            title_lug_approved="APPROVED_TITLE_3", text_en="English three",
            approved_lug="", status="approved",
        ),
        _lesson(
            lesson_id="l4", module_id="m1", lesson_order="4", title_en="Four",
            title_lug_approved="", text_en="English four",
            approved_lug="APPROVED_TEXT_4", status="approved",
        ),
        _lesson(
            lesson_id="l5", module_id="m2", lesson_order="1", title_en="Five",
            text_en="English five", draft_lug="DRAFT_TEXT", status="draft",
        ),
    ]
    _write(tmp_path, modules, lessons)
    output = tmp_path / "out" / "approved.json"

    count = export_approved(output_path=output, content_dir=tmp_path)

    data = json.loads(output.read_text(encoding="utf-8"))
    assert count == 2
    assert [m["id"] for m in data["modules"]] == ["m1"]
    assert [lesson["id"] for lesson in data["modules"][0]["lessons"]] == ["l2", "l4"]

    serialized = json.dumps(data, ensure_ascii=False)
    for forbidden in (
        "DRAFT_TEXT", "WORKING_TEXT", "DRAFT_TITLE", "WORKING_TITLE",
        "MODULE_DRAFT_NAME", "MODULE_WORKING_NAME", "DATA_LUG_DRAFT",
        "draft_lug", "edited_lug", "approved_lug", "reviewed_at", "status",
    ):
        assert forbidden not in serialized

    lesson = data["modules"][0]["lessons"][0]
    assert lesson["keyTerms"] == ["AI", "data"]
    assert lesson["versions"]["eng"]["keyTerms"] == [
        {"term": "AI", "explanation": "AI_EN_EXPLAIN"},
        {"term": "data", "explanation": "DATA_EN_EXPLAIN"},
    ]
    assert lesson["versions"]["lug"]["keyTerms"] == [
        {"term": "AI_LUG", "explanation": "AI_EXPLAIN"},
    ]
    assert lesson["versions"]["lug"]["text"] == "APPROVED_TEXT"
    assert lesson["versions"]["lug"]["stage"] == "approved"
    assert lesson["versions"]["eng"]["stage"] == "approved"

    fallback = data["modules"][0]["lessons"][1]
    assert fallback["versions"]["lug"]["title"] == "Four"

    assert "bw’amagezi" in output.read_text(encoding="utf-8")


def test_zero_approved_lessons_writes_a_valid_empty_course(tmp_path):
    modules, lessons = _one_module(
        lesson_id="l1", title_en="One", text_en="English one",
        draft_lug="DRAFT_TEXT", status="draft",
    )
    _write(tmp_path, modules, lessons)
    output = tmp_path / "approved.json"

    count = export_approved(output_path=output, content_dir=tmp_path)

    data = json.loads(output.read_text(encoding="utf-8"))
    assert count == 0
    assert data["modules"] == []
    assert data["defaultLanguage"] == "lug"
    assert data["languages"] == ["lug", "eng"]


def test_placeholder_in_luganda_stops_the_export(tmp_path):
    modules, lessons = _one_module(
        lesson_id="l1", title_en="One", title_lug_approved="TITLE",
        text_en="English one",
        approved_lug="[LUG: This lesson is not available.]", status="approved",
    )
    _write(tmp_path, modules, lessons)
    output = tmp_path / "approved.json"
    output.write_text('{"sentinel": true}', encoding="utf-8")

    with pytest.raises(ExportError, match="approved_lug"):
        export_approved(output_path=output, content_dir=tmp_path)

    assert output.read_text(encoding="utf-8") == '{"sentinel": true}'


def test_placeholder_in_english_stops_the_export(tmp_path):
    modules, lessons = _one_module(
        lesson_id="l1", title_en="[LUG: This lesson is not available.]",
        text_en="English one", title_lug_approved="TITLE",
        approved_lug="APPROVED_TEXT", status="approved",
    )
    _write(tmp_path, modules, lessons)

    with pytest.raises(ExportError, match="title_en"):
        export_approved(output_path=tmp_path / "approved.json", content_dir=tmp_path)


def test_placeholder_in_a_luganda_term_stops_the_export(tmp_path):
    modules, lessons = _one_module(
        lesson_id="l1", title_en="One", title_lug_approved="TITLE",
        text_en="English one", approved_lug="APPROVED_TEXT",
        key_terms="AI", status="approved",
    )
    glossary = [
        _term(
            term_id="ai", term_en="AI", explain_en="AI_EN_EXPLAIN",
            handling="translated", term_lug_approved="[LUG: AI]",
            explain_lug_approved="AI_EXPLAIN", status="approved",
        ),
    ]
    _write(tmp_path, modules, lessons, glossary=glossary)

    with pytest.raises(ExportError, match="term_lug_approved"):
        export_approved(output_path=tmp_path / "approved.json", content_dir=tmp_path)


def test_placeholder_in_an_english_explanation_stops_the_export(tmp_path):
    modules, lessons = _one_module(
        lesson_id="l1", title_en="One", title_lug_approved="TITLE",
        text_en="English one", approved_lug="APPROVED_TEXT",
        key_terms="AI", status="approved",
    )
    glossary = [
        _term(
            term_id="ai", term_en="AI",
            explain_en="[LUG: not translated yet]", handling="translated",
            status="draft",
        ),
    ]
    _write(tmp_path, modules, lessons, glossary=glossary)

    with pytest.raises(ExportError, match="explain_en"):
        export_approved(output_path=tmp_path / "approved.json", content_dir=tmp_path)


def test_luganda_terms_need_both_approved_sides_whatever_the_handling(tmp_path):
    modules, lessons = _one_module(
        lesson_id="l1", title_en="One", title_lug_approved="TITLE",
        text_en="English one", approved_lug="APPROVED_TEXT", status="approved",
        key_terms="translated;kept english;hinted;term only;explain only",
    )
    base = {"explain_en": "EN", "status": "approved"}
    glossary = [
        _term(term_id="t1", term_en="translated", handling="translated",
              term_lug_approved="LUG_T1", explain_lug_approved="X1", **base),
        _term(term_id="t2", term_en="kept english", handling="kept_english",
              term_lug_approved="LUG_T2", explain_lug_approved="X2", **base),
        _term(term_id="t3", term_en="hinted", handling="kept_english_with_hint",
              term_lug_approved="LUG_T3", explain_lug_approved="X3", **base),
        _term(term_id="t4", term_en="term only", handling="translated",
              term_lug_approved="LUG_T4", explain_lug_approved="", **base),
        _term(term_id="t5", term_en="explain only", handling="kept_english",
              term_lug_approved="", explain_lug_approved="X5", **base),
    ]
    _write(tmp_path, modules, lessons, glossary=glossary)
    output = tmp_path / "approved.json"

    export_approved(output_path=output, content_dir=tmp_path)

    lesson = json.loads(output.read_text(encoding="utf-8"))["modules"][0]["lessons"][0]
    assert [entry["term"] for entry in lesson["versions"]["lug"]["keyTerms"]] == [
        "LUG_T1", "LUG_T2", "LUG_T3",
    ]
    assert [entry["term"] for entry in lesson["versions"]["eng"]["keyTerms"]] == [
        "translated", "kept english", "hinted", "term only", "explain only",
    ]


def test_default_output_is_the_site_file():
    assert DEFAULT_OUTPUT == ROOT.joinpath("web", "public", "data", "approved.json")


def test_committed_site_file_is_approved_only():
    data = json.loads(COMMITTED.read_text(encoding="utf-8"))

    assert set(data) == {"schemaVersion", "defaultLanguage", "languages", "modules"}
    assert data["defaultLanguage"] == "lug"
    assert data["languages"] == ["lug", "eng"]
    for module in data["modules"]:
        assert set(module) == {"id", "order", "versions", "lessons"}
        assert set(module["versions"]) == {"eng", "lug"}
        for version in module["versions"].values():
            assert set(version) == {"name", "stage"}
            assert version["stage"] == "approved"
        for lesson in module["lessons"]:
            assert set(lesson) == {"id", "order", "keyTerms", "versions"}
            assert all(isinstance(term, str) for term in lesson["keyTerms"])
            assert set(lesson["versions"]) == {"eng", "lug"}
            for version in lesson["versions"].values():
                assert set(version) == {"title", "text", "stage", "keyTerms"}
                assert version["stage"] == "approved"
                for entry in version["keyTerms"]:
                    assert set(entry) == {"term", "explanation"}
                    assert entry["term"] and entry["explanation"]

    assert "[LUG:" not in COMMITTED.read_text(encoding="utf-8")


def test_committed_site_file_is_current(tmp_path):
    fresh = tmp_path / "approved.json"
    export_approved(output_path=fresh, content_dir=ROOT / "content")

    # git checks the file out with CRLF on Windows; compare the JSON content.
    fresh_bytes = fresh.read_bytes().replace(b"\r\n", b"\n")
    committed_bytes = COMMITTED.read_bytes().replace(b"\r\n", b"\n")
    if fresh_bytes != committed_bytes:
        pytest.fail("web/public/data/approved.json is stale; run python -m src.export_approved")
