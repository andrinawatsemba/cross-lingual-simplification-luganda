"""Clean public English-Luganda data and split it (report 3.2.3 + 3.2.5).

Put Kimera / SALT files (CSV or TSV) in data/parallel/raw/. Check each dataset's licence first.

  python -m src.prepare_parallel --en-col en --lug-col lug

Steps: read -> strip -> drop empty -> drop duplicates -> drop odd length ratios / very long
pairs -> shuffle -> split -> remove overlap with the test texts and FLORES -> train.csv, val.csv
"""
from __future__ import annotations

import argparse

import pandas as pd

from .common import ROOT, load_yaml, words, write_csv
from .overlap_check import remove_overlap, test_pool


def load_raw(folder, en_col: str, lug_col: str) -> pd.DataFrame:
    frames = []
    for f in sorted(folder.glob("*")):
        if f.suffix.lower() not in (".csv", ".tsv", ".txt"):
            continue
        sep = "\t" if f.suffix.lower() in (".tsv", ".txt") else ","
        d = pd.read_csv(f, sep=sep, dtype=str, keep_default_na=False, encoding="utf-8-sig")
        frames.append(d[[en_col, lug_col]].rename(columns={en_col: "en", lug_col: "lug"}).assign(source=f.name))
    if not frames:
        raise SystemExit(f"No .csv/.tsv files found in {folder}")
    return pd.concat(frames, ignore_index=True)


def clean(df: pd.DataFrame, min_words=2, max_words=100, ratio=(0.3, 3.0)) -> pd.DataFrame:
    df = df.copy()
    df["en"], df["lug"] = df["en"].str.strip(), df["lug"].str.strip()
    df = df[(df["en"] != "") & (df["lug"] != "")]
    df = df.drop_duplicates(subset=["en", "lug"])
    n_en, n_lug = df["en"].map(lambda t: len(words(t))), df["lug"].map(lambda t: len(words(t)))
    r = n_lug / n_en.clip(lower=1)
    keep = (n_en >= min_words) & (n_lug >= min_words) & (n_en <= max_words) & (n_lug <= max_words) \
        & (r >= ratio[0]) & (r <= ratio[1])
    return df[keep].reset_index(drop=True)


def split(df: pd.DataFrame, seed: int, val_frac=0.05, val_max=2000):
    df = df.sample(frac=1, random_state=seed).reset_index(drop=True)
    n_val = min(int(len(df) * val_frac), val_max)
    return df.iloc[n_val:].reset_index(drop=True), df.iloc[:n_val].reset_index(drop=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--en-col", default="en")
    ap.add_argument("--lug-col", default="lug")
    ap.add_argument("--skip-overlap", action="store_true")
    a = ap.parse_args()
    cfg = load_yaml("settings.yaml")

    raw = load_raw(ROOT / cfg["paths"]["parallel_raw"], a.en_col, a.lug_col)
    cleaned = clean(raw)
    print(f"raw {len(raw)} -> cleaned {len(cleaned)}")
    train, val = split(cleaned, cfg["seed"])
    if not a.skip_overlap:
        pool = test_pool(cfg)
        train, d1 = remove_overlap(train, ["en", "lug"], pool)
        val, d2 = remove_overlap(val, ["en", "lug"], pool)
        print(f"overlap removed: train {len(d1)}, val {len(d2)}")
    write_csv(train, ROOT / cfg["paths"]["parallel_train"])
    write_csv(val, ROOT / cfg["paths"]["parallel_val"])
    print(f"train {len(train)}, val {len(val)}")


if __name__ == "__main__":
    main()
