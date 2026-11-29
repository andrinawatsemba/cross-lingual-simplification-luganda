"""Tests for the model-selection metrics (no GPU needed). Run: pytest -q"""
import sys

import pandas as pd
import pytest

from src.metrics import (bootstrap_ci, chrf, evaluate, key_term_stats,
                         load_glossary_terms, main, number_stats)
from src.common import write_csv


def _glossary(tmp_path, rows):
    cols = ["term_en", "handling", "term_lug_approved", "status"]
    df = pd.DataFrame(rows, columns=cols)
    path = tmp_path / "glossary.csv"
    write_csv(df, path)
    return path


# ---------- chrF++ ----------
def test_chrf_identical_text_scores_100():
    assert chrf(["a b c d"], ["a b c d"]) == pytest.approx(100.0)


def test_chrf_different_text_scores_lower():
    same = chrf(["a b c d"], ["a b c d"])
    other = chrf(["w x y z"], ["a b c d"])
    assert other < same
    assert 0 <= other <= 100


def test_bootstrap_ci_shape_and_bounds():
    hyps = ["a b c", "x y z", "a b", "p q r"]
    refs = ["a b c", "x y", "a b", "p q"]
    lo, hi = bootstrap_ci(hyps, refs, n_boot=50)
    assert lo <= hi
    assert 0 <= lo <= 100 and 0 <= hi <= 100


# ---------- key terms ----------
def test_glossary_uses_approved_rows_only(tmp_path):
    path = _glossary(tmp_path, [
        ("data", "kept_english_with_hint", "Bwiino", "approved"),
        ("algorithm", "translated", "engine steps", "draft"),
    ])
    terms = load_glossary_terms(path)
    assert [t["term_en"] for t in terms] == ["data"]
    assert "Bwiino" in terms[0]["forms"]


def test_key_term_hit_and_miss(tmp_path):
    path = _glossary(tmp_path, [
        ("algorithm", "translated", "engine steps", "approved"),
    ])
    terms = load_glossary_terms(path)
    pairs = [
        ("An algorithm solves it.", "engine steps solve it."),   # hit
        ("An algorithm solves it.", "it just solves it."),        # miss
    ]
    stats = key_term_stats(pairs, terms)
    assert stats["opportunities"] == 2
    assert stats["hits"] == 1
    assert stats["accuracy"] == pytest.approx(0.5)


def test_kept_english_term_is_accepted_both_ways(tmp_path):
    path = _glossary(tmp_path, [
        ("data", "kept_english_with_hint", "Bwiino", "approved"),
    ])
    terms = load_glossary_terms(path)
    pairs = [
        ("Data helps.", "data helps."),      # kept in English -> hit
        ("Data helps.", "Bwiino helps."),    # approved Luganda form -> hit
        ("Data helps.", "it helps."),        # miss
    ]
    stats = key_term_stats(pairs, terms)
    assert stats["hits"] == 2
    assert stats["opportunities"] == 3


def test_key_term_matching_is_whole_word(tmp_path):
    path = _glossary(tmp_path, [("AI", "kept_english_with_hint", "AI", "approved")])
    terms = load_glossary_terms(path)
    stats = key_term_stats([("AI is new.", "AIDS is new.")], terms)
    assert stats["opportunities"] == 1
    assert stats["hits"] == 0


def test_empty_glossary_gives_no_opportunities():
    stats = key_term_stats([("An algorithm solves it.", "x")], [])
    assert stats["opportunities"] == 0
    assert stats["accuracy"] is None


# ---------- numbers ----------
def test_number_stats_counts_multiset_matches():
    pairs = [("We have 3 apples and 10 pears.", "We have 3 pears.")]
    stats = number_stats(pairs)
    assert stats["total"] == 2
    assert stats["matched"] == 1
    assert stats["accuracy"] == pytest.approx(0.5)


def test_number_stats_none_when_no_numbers():
    stats = number_stats([("No numbers here.", "Nothing here.")])
    assert stats["total"] == 0
    assert stats["accuracy"] is None


# ---------- one file end to end ----------
def test_evaluate_returns_one_row(tmp_path):
    out = tmp_path / "m.csv"
    write_csv(pd.DataFrame([
        {"id": "S1", "english": "An algorithm adds 2.", "reference_lug": "ref one",
         "output": "engine steps add 2"},
    ]), out)
    row = evaluate(out, [{"term_en": "algorithm", "forms": ["engine steps"]}])
    assert row["model"] == "m"
    assert row["n_items"] == 1
    assert row["term_hits"] == 1
    assert row["term_opportunities"] == 1
    assert row["number_matched"] == 1


# ---------- summary lands in a folder that does not exist yet ----------
def test_summary_is_written_into_a_fresh_folder(tmp_path, monkeypatch):
    out = tmp_path / "brand" / "new" / "summary.csv"
    model_csv = tmp_path / "m.csv"
    write_csv(pd.DataFrame([
        {"id": "S1", "english": "one", "reference_lug": "r", "output": "o"},
    ]), model_csv)
    monkeypatch.setattr(sys, "argv", ["metrics", "--files", str(model_csv),
                                      "--glossary", str(_glossary(tmp_path, [])),
                                      "--out", str(out)])
    main()
    assert out.exists()
