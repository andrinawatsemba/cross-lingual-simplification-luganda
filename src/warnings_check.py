"""Automatic WARNING flags (report 3.7.2). Flags only: never used to score or rank.

  python -m src.warnings_check outputs/phase1/*.csv --out results/tables/warnings_phase1.csv

Flags: empty, same_as_source, length_ratio, repeat_loop, missing_numbers, back_translation_low
(the last one only if the file has a back_translation column; see backtranslate.py).
"""
from __future__ import annotations

import argparse
import re

import pandas as pd

from .common import ROOT, find_numbers, load_yaml, read_csv, words, write_csv


def has_repeat_loop(text: str, run: int) -> bool:
    toks = words(text)
    count = 1
    for a, b in zip(toks, toks[1:]):
        count = count + 1 if a == b else 1
        if count >= run:
            return True
    return False


def chrf(a: str, b: str) -> float:
    from sacrebleu.metrics import CHRF

    return CHRF(word_order=2).sentence_score(a, [b]).score


def flag_row(row, cfg: dict) -> dict:
    w = cfg["warnings"]
    src, out = row["source"], row["output"]
    n_src, n_out = len(words(src)), len(words(out))
    ratio = n_out / n_src if n_src else 0.0
    out_nums = set(find_numbers(out))
    missing = [n for n in find_numbers(src) if n not in out_nums]
    flags = {
        "empty": n_out == 0,
        "same_as_source": bool(out.strip()) and out.strip().lower() == src.strip().lower(),
        "length_ratio": ratio < w["length_ratio_min"] or ratio > w["length_ratio_max"],
        "repeat_loop": has_repeat_loop(out, w["repeat_run"]),
        "missing_numbers": bool(missing),
    }
    bt = row.get("back_translation", "")
    if bt != "":
        flags["back_translation_low"] = chrf(bt, src) < w["back_translation_chrf_min"]
    return {"words_ratio": round(ratio, 2), **flags}


def check(df: pd.DataFrame, cfg: dict) -> pd.DataFrame:
    rows = []
    for _, r in df.iterrows():
        rows.append({"text_id": r["text_id"], "pipeline": r["pipeline"], **flag_row(r, cfg)})
    res = pd.DataFrame(rows)
    flag_cols = [c for c in res.columns if c not in ("text_id", "pipeline", "words_ratio")]
    res["any_flag"] = res[flag_cols].any(axis=1)
    return res


def summary(res: pd.DataFrame) -> pd.DataFrame:
    flag_cols = [c for c in res.columns if c not in ("text_id", "pipeline", "words_ratio")]
    return res.groupby("pipeline")[flag_cols].mean().round(3).reset_index()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    cfg = load_yaml("settings.yaml")
    df = pd.concat([read_csv(f) for f in a.files], ignore_index=True)
    res = check(df, cfg)
    write_csv(res, ROOT / a.out)
    s = summary(res)
    write_csv(s, str(ROOT / a.out).replace(".csv", "_summary.csv"))
    print(s.to_string(index=False))


if __name__ == "__main__":
    main()
