"""Leakage check (report 3.2.5): remove training items that overlap the test data.

Test pool = the 60 test texts + FLORES-200 sentences (English and Luganda sides).
An item is dropped if, after lowercasing and removing punctuation, it
  (a) is contained in a test string (4+ words), or contains a whole test string, or
  (b) shares at least 60% of its word 5-grams with the test pool.

  python -m src.overlap_check --train data/parallel/train.csv --cols en lug --out data/parallel/train_clean.csv
  python -m src.overlap_check --train data/simplification_pairs/pairs.csv --cols english_source luganda_simple \
      --out data/simplification_pairs/pairs_clean.csv
"""
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from .common import ROOT, load_yaml, norm, read_csv, write_csv


def ngrams(tokens: list[str], n: int = 5) -> set[tuple]:
    return {tuple(tokens[i:i + n]) for i in range(len(tokens) - n + 1)}


def build_pool(test_strings: list[str]):
    normed = [norm(s) for s in test_strings if s.strip()]
    grams: set[tuple] = set()
    for s in normed:
        grams |= ngrams(s.split())
    return normed, grams


def is_overlap(text: str, pool_normed: list[str], pool_grams: set, min_words: int = 4, frac: float = 0.6) -> bool:
    t = norm(text)
    toks = t.split()
    if len(toks) < min_words:
        return False  # very short strings ("thank you") are harmless and common
    for s in pool_normed:
        if t in s or (len(s.split()) >= min_words and s in t):
            return True
    g = ngrams(toks)
    return bool(g) and len(g & pool_grams) / len(g) >= frac


def remove_overlap(df: pd.DataFrame, cols: list[str], test_strings: list[str]):
    pool_normed, pool_grams = build_pool(test_strings)
    bad = df.apply(lambda r: any(is_overlap(r[c], pool_normed, pool_grams) for c in cols), axis=1)
    return df[~bad].reset_index(drop=True), df[bad].reset_index(drop=True)


def test_pool(cfg: dict) -> list[str]:
    pool = list(read_csv(ROOT / cfg["paths"]["texts"])["text"])
    flores = ROOT / cfg["paths"]["flores"]
    if flores.exists():
        f = read_csv(flores)
        pool += list(f["en"]) + list(f["lug"])
    else:
        print("WARNING: FLORES file not found; checking against the 60 test texts only.")
    return pool


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--train", required=True)
    ap.add_argument("--cols", nargs="+", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    cfg = load_yaml("settings.yaml")
    df = read_csv(ROOT / a.train)
    kept, dropped = remove_overlap(df, a.cols, test_pool(cfg))
    write_csv(kept, ROOT / a.out)
    report = ROOT / "results/tables" / f"overlap_{Path(a.train).stem}.csv"
    write_csv(dropped, report)
    print(f"kept {len(kept)}, removed {len(dropped)} overlapping items (list: {report})")


if __name__ == "__main__":
    main()
