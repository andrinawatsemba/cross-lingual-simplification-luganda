"""Term Approve/Unpublish update the site; Save edit never does."""
import json
from pathlib import Path

import pandas as pd

from src.course_store import (
    GLOSSARY_COLUMNS,
    LESSON_COLUMNS,
    MODULE_COLUMNS,
    load_glossary_terms,
    save_term_edit,
)
from src.export_approved import export_approved
from src.review_actions import (
    approve_term_and_export,
    term_message,
    unpublish_term_and_export,
)


def _row(columns, **values):
    row = {c: "" for c in columns}
    row.update(values)
    return row


def _write(tmp_path: Path, terms) -> Path:
    modules = [
        _row(
            MODULE_COLUMNS,
            module_id="m1", module_order="1", module_en="Module One",
            module_lug_approved="MODULE_NAME", status="approved",
        )
    ]
    lessons = [
        _row(
            LESSON_COLUMNS,
            lesson_id="l1", module_id="m1", lesson_order="1", title_en="One",
            title_lug_approved="TITLE", text_en="English one",
            key_terms="AI", approved_lug="TEXT", status="approved",
            reviewed_at="2026-11-10",
        )
    ]
    pd.DataFrame(modules, columns=MODULE_COLUMNS).to_csv(
        tmp_path / "modules.csv", index=False, encoding="utf-8-sig"
    )
    pd.DataFrame(lessons, columns=LESSON_COLUMNS).to_csv(
        tmp_path / "course.csv", index=False, encoding="utf-8-sig"
    )
    pd.DataFrame(terms, columns=GLOSSARY_COLUMNS).to_csv(
        tmp_path / "glossary.csv", index=False, encoding="utf-8-sig"
    )
    return tmp_path


def _term(status="draft", **values):
    return _row(
        GLOSSARY_COLUMNS,
        term_id="ai", term_en="AI", explain_en="AI_EN_EXPLAIN",
        status=status, **values,
    )


def _site(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _lug_terms(site: dict) -> list:
    return site["modules"][0]["lessons"][0]["versions"]["lug"]["keyTerms"]


def test_approve_exports_the_term(tmp_path):
    _write(
        tmp_path,
        [
            _term(
                handling="translated",
                term_lug_edited="AI_LUG", explain_lug_edited="AI_EXPLAIN_LUG",
            )
        ],
    )
    output = tmp_path / "site.json"
    export_approved(output_path=output, content_dir=tmp_path)
    assert _lug_terms(_site(output)) == []

    result = approve_term_and_export("ai", output_path=output, content_dir=tmp_path)

    assert result == {"ok": True, "lessons": 1, "error": None}
    stored = load_glossary_terms(tmp_path).iloc[0]
    assert stored["status"] == "approved"
    assert stored["term_lug_approved"] == "AI_LUG"
    assert stored["explain_lug_approved"] == "AI_EXPLAIN_LUG"
    assert _lug_terms(_site(output)) == [
        {"term": "AI_LUG", "explanation": "AI_EXPLAIN_LUG"}
    ]
    assert term_message("approved", 1) == "Term approved. Site data updated: 1 lesson live."


def test_approve_without_a_handling_choice_keeps_the_term_draft(tmp_path):
    _write(tmp_path, [_term(term_lug_edited="AI_LUG", explain_lug_edited="AI_LUG_EXPLAIN")])
    output = tmp_path / "site.json"
    export_approved(output_path=output, content_dir=tmp_path)
    before = output.read_bytes()

    result = approve_term_and_export("ai", output_path=output, content_dir=tmp_path)

    assert result["ok"] is False
    assert "handled" in result["error"]
    assert load_glossary_terms(tmp_path).iloc[0]["status"] == "draft"
    assert output.read_bytes() == before


def test_unpublish_hides_the_term_and_exports(tmp_path):
    _write(
        tmp_path,
        [
            _term(
                handling="kept_english", term_lug_edited="AI_LUG",
                explain_lug_edited="AI_EXPLAIN_LUG",
                term_lug_approved="AI_LUG", explain_lug_approved="AI_EXPLAIN_LUG",
                status="approved",
            )
        ],
    )
    output = tmp_path / "site.json"
    export_approved(output_path=output, content_dir=tmp_path)
    assert _lug_terms(_site(output))

    result = unpublish_term_and_export("ai", output_path=output, content_dir=tmp_path)

    assert result == {"ok": True, "lessons": 1, "error": None}
    stored = load_glossary_terms(tmp_path).iloc[0]
    assert stored["status"] == "draft"
    assert stored["term_lug_approved"] == "AI_LUG"
    assert _lug_terms(_site(output)) == []
    assert term_message("unpublished", 1) == (
        "Term unpublished. Site data updated: 1 lesson live."
    )


def test_save_edit_never_exports(tmp_path):
    _write(
        tmp_path,
        [
            _term(
                handling="translated", term_lug_edited="AI_LUG",
                explain_lug_edited="AI_EXPLAIN_LUG",
                term_lug_approved="AI_LUG", explain_lug_approved="AI_EXPLAIN_LUG",
                status="approved",
            )
        ],
    )
    output = tmp_path / "site.json"
    export_approved(output_path=output, content_dir=tmp_path)
    before = output.read_bytes()

    save_term_edit("ai", "translated", "NEW_TERM", "NEW_EXPLAIN", content_dir=tmp_path)

    assert output.read_bytes() == before
    stored = load_glossary_terms(tmp_path).iloc[0]
    assert stored["term_lug_edited"] == "NEW_TERM"
    assert stored["term_lug_approved"] == "AI_LUG"
    assert stored["explain_lug_approved"] == "AI_EXPLAIN_LUG"
    assert stored["status"] == "approved"
