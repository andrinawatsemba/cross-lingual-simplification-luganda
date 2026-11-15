"""The glossary store keeps three Luganda stages apart, like lessons and modules."""
from pathlib import Path

import pandas as pd
import pytest

from src.course_store import (
    GLOSSARY_COLUMNS,
    GLOSSARY_HANDLINGS,
    LESSON_COLUMNS,
    MODULE_COLUMNS,
    ContentError,
    approve_term,
    learner_terms,
    load_glossary_terms,
    load_lessons,
    save_term_edit,
    term_status,
    unpublish_term,
)

ROOT = Path(__file__).resolve().parents[1]
COMMITTED = ROOT / "content" / "glossary.csv"


def _row(columns, **values):
    row = {c: "" for c in columns}
    row.update(values)
    return row


def _term(**values):
    return _row(GLOSSARY_COLUMNS, **values)


def _write_glossary(tmp_path: Path, terms) -> Path:
    pd.DataFrame(terms, columns=GLOSSARY_COLUMNS).to_csv(
        tmp_path / "glossary.csv", index=False, encoding="utf-8-sig"
    )
    return tmp_path


def _content(tmp_path: Path) -> Path:
    terms = [
        _term(
            term_id="data", term_en="data", explain_en="Pieces of information.",
            handling="translated", term_lug_draft="DATA_DRAFT",
            explain_lug_draft="EXPLAIN_DRAFT", status="draft",
        ),
        _term(
            term_id="prompt", term_en="prompt", explain_en="What you ask an AI.",
            handling="kept_english", term_lug_draft="PROMPT_DRAFT",
            term_lug_edited="PROMPT_WORK", term_lug_approved="PROMPT_APPROVED",
            explain_lug_draft="EXPLAIN_DRAFT",
            explain_lug_edited="EXPLAIN_WORK", explain_lug_approved="EXPLAIN_APPROVED",
            status="approved",
        ),
        _term(
            term_id="model", term_en="model", explain_en="What training makes.",
            handling="kept_english_with_hint", term_lug_draft="MODEL_DRAFT",
            term_lug_edited="MODEL_WORK", term_lug_approved="MODEL_APPROVED",
            explain_lug_draft="EXPLAIN_DRAFT", status="approved",
        ),
    ]
    return _write_glossary(tmp_path, terms)


def test_loader_reads_empty_cells_as_empty_strings(tmp_path):
    content = _content(tmp_path)

    terms = load_glossary_terms(content)

    assert list(terms.columns) == GLOSSARY_COLUMNS
    row = terms.set_index("term_id").loc["data"]
    for column in (
        "term_lug_edited", "term_lug_approved",
        "explain_lug_edited", "explain_lug_approved", "reviewed_at",
    ):
        assert row[column] == ""
        assert row[column].strip() == ""
    assert row["status"] == "draft"


def test_save_edit_keeps_drafts_and_approvals_untouched(tmp_path):
    content = _content(tmp_path)

    save_term_edit("data", "translated", "DATA_WORK", "EXPLAIN_WORK", content_dir=content)

    row = load_glossary_terms(content).set_index("term_id").loc["data"]
    assert row["handling"] == "translated"
    assert row["term_lug_edited"] == "DATA_WORK"
    assert row["explain_lug_edited"] == "EXPLAIN_WORK"
    assert row["term_lug_draft"] == "DATA_DRAFT"
    assert row["explain_lug_draft"] == "EXPLAIN_DRAFT"
    assert row["term_lug_approved"] == ""
    assert row["explain_lug_approved"] == ""
    assert row["status"] == "draft"


def test_approve_publishes_both_luganda_sides(tmp_path):
    content = _content(tmp_path)
    save_term_edit("data", "translated", "DATA_WORK", "EXPLAIN_WORK", content_dir=content)

    approve_term("data", content_dir=content)

    row = load_glossary_terms(content).set_index("term_id").loc["data"]
    assert row["term_lug_approved"] == "DATA_WORK"
    assert row["explain_lug_approved"] == "EXPLAIN_WORK"
    assert row["status"] == "approved"
    assert row["reviewed_at"]
    assert row["term_lug_draft"] == "DATA_DRAFT"
    assert row["explain_lug_draft"] == "EXPLAIN_DRAFT"


def test_approve_refuses_an_empty_handling(tmp_path):
    content = _content(tmp_path)
    save_term_edit("data", "", "DATA_WORK", "EXPLAIN_WORK", content_dir=content)

    with pytest.raises(ContentError, match="handled"):
        approve_term("data", content_dir=content)


def test_approve_refuses_an_unknown_handling(tmp_path):
    content = _content(tmp_path)
    save_term_edit("data", "english-ish", "DATA_WORK", "EXPLAIN_WORK", content_dir=content)

    with pytest.raises(ContentError, match="handled"):
        approve_term("data", content_dir=content)


def test_approve_refuses_an_empty_term_box(tmp_path):
    content = _content(tmp_path)
    save_term_edit("data", "translated", "", "EXPLAIN_WORK", content_dir=content)

    with pytest.raises(ContentError, match="Luganda term"):
        approve_term("data", content_dir=content)


def test_approve_refuses_an_empty_explanation_box(tmp_path):
    content = _content(tmp_path)
    save_term_edit("data", "translated", "DATA_WORK", "", content_dir=content)

    with pytest.raises(ContentError, match="Luganda explanation"):
        approve_term("data", content_dir=content)


def test_learner_terms_need_both_approved_sides_and_any_handling_counts(tmp_path):
    content = _content(tmp_path)

    visible = learner_terms(content)

    assert visible["term_id"].tolist() == ["prompt"]
    kept = visible.set_index("term_id").loc["prompt"]
    assert kept["handling"] == "kept_english"
    assert kept["term_lug_approved"] == "PROMPT_APPROVED"
    assert kept["explain_lug_approved"] == "EXPLAIN_APPROVED"


def test_learner_terms_hide_a_term_with_only_the_term_approved(tmp_path):
    content = _content(tmp_path)

    assert "model" not in learner_terms(content)["term_id"].tolist()

    save_term_edit(
        "model", "kept_english_with_hint", "MODEL_WORK_2", "EXPLAIN_WORK", content_dir=content
    )
    approve_term("model", content_dir=content)

    published = learner_terms(content).set_index("term_id").loc["model"]
    assert published["handling"] == "kept_english_with_hint"
    assert published["explain_lug_approved"] == "EXPLAIN_WORK"


def test_unpublish_hides_the_term_but_keeps_the_approved_luganda(tmp_path):
    content = _content(tmp_path)
    assert "prompt" in learner_terms(content)["term_id"].tolist()

    unpublish_term("prompt", content_dir=content)

    row = load_glossary_terms(content).set_index("term_id").loc["prompt"]
    assert row["status"] == "draft"
    assert row["term_lug_approved"] == "PROMPT_APPROVED"
    assert row["explain_lug_approved"] == "EXPLAIN_APPROVED"
    assert "prompt" not in learner_terms(content)["term_id"].tolist()


def test_unknown_term_is_refused(tmp_path):
    content = _content(tmp_path)

    with pytest.raises(ContentError):
        save_term_edit("missing", "translated", "TERM", "EXPLAIN", content_dir=content)
    with pytest.raises(ContentError):
        approve_term("missing", content_dir=content)
    with pytest.raises(ContentError):
        unpublish_term("missing", content_dir=content)


def test_term_status_labels():
    base = {
        "status": "approved",
        "term_lug_edited": "SAME TERM",
        "term_lug_approved": "SAME TERM",
        "explain_lug_edited": "SAME EXPLANATION",
        "explain_lug_approved": "SAME EXPLANATION",
    }

    assert term_status(base) == "Approved"
    assert term_status({**base, "status": "draft"}) == "Draft"
    assert term_status({**base, "term_lug_edited": "CHANGED"}) == "Approved, edited since"
    assert (
        term_status({**base, "explain_lug_edited": "CHANGED"})
        == "Approved, edited since"
    )


def test_committed_glossary_matches_the_course_and_follows_the_trust_rules():
    terms = load_glossary_terms()
    lessons = load_lessons()

    course_terms = {
        term.strip()
        for value in lessons["key_terms"]
        for term in value.split(";")
        if term.strip()
    }
    assert len(terms) == 23
    assert terms["term_id"].is_unique
    assert set(terms["term_en"]) == course_terms
    assert (terms["explain_en"].str.strip() != "").all()
    assert set(terms["status"]) <= {"draft", "approved"}
    assert set(terms["handling"]) <= {"", *GLOSSARY_HANDLINGS}

    approved = terms[terms["status"] == "approved"]
    drafts = terms[terms["status"] == "draft"]
    # An approved row must satisfy approve_term(): a handling choice and both
    # approved Luganda sides, so nothing half-approved can reach learners.
    assert (approved["handling"] != "").all()
    assert (approved["term_lug_approved"].str.strip() != "").all()
    assert (approved["explain_lug_approved"].str.strip() != "").all()
    assert (approved["reviewed_at"].str.strip() != "").all()
    # Drafts never carry approved Luganda or a review date.
    for column in ("term_lug_approved", "explain_lug_approved"):
        assert (drafts[column] == "").all(), column
    assert (drafts["reviewed_at"] == "").all()
    assert set(GLOSSARY_HANDLINGS) == {
        "translated", "kept_english", "kept_english_with_hint"
    }
