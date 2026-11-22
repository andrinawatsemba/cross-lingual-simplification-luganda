"""Scores for the model selection run. Laptop only: no model, no GPU.

chrF++ (sacrebleu) with a bootstrap 95% CI, key-term accuracy against the
approved glossary, and number accuracy.

  python -m src.metrics --files outputs/model_selection/nllb.csv outputs/model_selection/translategemma-4b.csv
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

import numpy as np
import pandas as pd

from .common import ROOT, find_numbers, read_csv, write_csv

SEED = 42
N_BOOT = 1000
KEPT_ENGLISH = {"kept_english", "kept_english_with_hint"}


# ---------- chrF++ ----------
def chrf(hypotheses: list[str], references: list[str]) -> float:
    import sacrebleu

    return float(sacrebleu.corpus_chrf(hypotheses, [references], word_order=2).score)


def bootstrap_ci(hypotheses: list[str], references: list[str], n_boot: int = N_BOOT,
                 seed: int = SEED, level: float = 0.95) -> tuple[float, float]:
    """Resample items with replacement and report the percentile interval."""
    rng = np.random.default_rng(seed)
    n = len(hypotheses)
    scores = np.empty(n_boot)
    for i in range(n_boot):
        idx = rng.integers(0, n, size=n)
        scores[i] = chrf([hypotheses[j] for j in idx], [references[j] for j in idx])
    alpha = (1.0 - level) / 2.0
    lo, hi = np.quantile(scores, [alpha, 1.0 - alpha])
    return float(lo), float(hi)


# ---------- key terms ----------
def load_glossary_terms(path) -> list[dict]:
    """Approved rows only. Each term keeps its accepted forms.

    Accepted forms = term_lug_approved split on ';', plus the English term itself
    when the handling keeps it in English.
    """
    g = read_csv(path)
    if g.empty or "status" not in g.columns:
        return []
    g = g[g["status"].str.strip().str.lower() == "approved"]
    terms = []
    for _, r in g.iterrows():
        term = str(r.get("term_en", "")).strip()
        if not term:
            continue
        forms = [f.strip() for f in str(r.get("term_lug_approved", "")).split(";") if f.strip()]
        if str(r.get("handling", "")).strip() in KEPT_ENGLISH:
            forms.append(term)
        terms.append({"term_en": term, "forms": forms})
    return terms


def _has(text: str, form: str) -> bool:
    if not form:
        return False
    return re.search(r"(?<!\w)" + re.escape(form) + r"(?!\w)", text, flags=re.IGNORECASE) is not None


def key_term_stats(pairs: list[tuple[str, str]], terms: list[dict]) -> dict:
    """Opportunity when the English name appears in the English item; hit when any form is in the output."""
    hits = opportunities = 0
    for english, output in pairs:
        for t in terms:
            if _has(english, t["term_en"]):
                opportunities += 1
                if any(_has(output, form) for form in t["forms"]):
                    hits += 1
    return {"hits": hits, "opportunities": opportunities,
            "accuracy": hits / opportunities if opportunities else None,
            "n_terms": len(terms)}


# ---------- numbers ----------
def number_stats(pairs: list[tuple[str, str]]) -> dict:
    """Share of source numbers (multiset) that also appear in the output."""
    matched = total = 0
    for english, output in pairs:
        remaining = find_numbers(output)
        for n in find_numbers(english):
            total += 1
            if n in remaining:
                remaining.remove(n)
                matched += 1
    return {"matched": matched, "total": total,
            "accuracy": matched / total if total else None}


# ---------- one file ----------
def evaluate(path, terms: list[dict], ref_col: str = "reference_lug", out_col: str = "output") -> dict:
    df = read_csv(path)
    hypotheses = df[out_col].tolist()
    references = df[ref_col].tolist()
    pairs = list(zip(df["english"].tolist(), hypotheses))
    score = chrf(hypotheses, references)
    lo, hi = bootstrap_ci(hypotheses, references)
    kt = key_term_stats(pairs, terms)
    ns = number_stats(pairs)
    return {
        "model": Path(path).stem,
        "n_items": len(df),
        "chrfpp": round(score, 2),
        "chrfpp_ci_low": round(lo, 2),
        "chrfpp_ci_high": round(hi, 2),
        "term_hits": kt["hits"],
        "term_opportunities": kt["opportunities"],
        "term_accuracy": round(kt["accuracy"], 3) if kt["accuracy"] is not None else "",
        "number_matched": ns["matched"],
        "number_total": ns["total"],
        "number_accuracy": round(ns["accuracy"], 3) if ns["accuracy"] is not None else "",
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--files", nargs="+", required=True, help="outputs/model_selection/<model>.csv")
    ap.add_argument("--glossary", default="content/glossary.csv")
    ap.add_argument("--out", default="results/model_selection/summary.csv")
    a = ap.parse_args()

    terms = load_glossary_terms(ROOT / a.glossary)
    print(f"Glossary terms usable (approved): {len(terms)}")
    for t in terms:
        print(f"  - {t['term_en']}: {len(t['forms'])} accepted form(s)")

    rows = [evaluate(ROOT / f, terms) for f in a.files]
    summary = pd.DataFrame(rows)
    out_path = ROOT / a.out
    out_path.parent.mkdir(parents=True, exist_ok=True)
    write_csv(summary, out_path)
    print(summary.to_string(index=False))
    print(f"Saved {a.out}")


if __name__ == "__main__":
    main()
