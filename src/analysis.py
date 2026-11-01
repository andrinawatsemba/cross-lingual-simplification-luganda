"""Descriptive analysis (report 3.7.5). No significance claims: 60 texts, a few readers.

  python -m src.analysis --sets phase1
  python -m src.analysis --sets phase1 phase2
  python -m src.analysis --sets phase1 --gate        # needs numbers in config/gate.yaml

Reads:   ratings/answer_key/{set}_answer_key.csv
         ratings/completed/{set}_reader*.xlsx|csv     (what readers send back)
         ratings/error_tagging/{set}_tagging.xlsx     (your filled-in error counts)
Writes:  results/tables/*.csv
"""
from __future__ import annotations

import argparse
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd

from .common import ERROR_COLS, RATING_COLS, ROOT, load_yaml, read_csv, read_table, write_csv


# ---------- loading ----------
def load_ratings(sets: list[str], root: Path = ROOT) -> pd.DataFrame:
    frames = []
    for s in sets:
        key = read_csv(root / "ratings/answer_key" / f"{s}_answer_key.csv")
        files = sorted((root / "ratings/completed").glob(f"{s}_reader*"))
        files = [f for f in files if f.suffix.lower() in (".xlsx", ".csv")]
        if not files:
            print(f"note: no completed reader files for '{s}' in ratings/completed/")
        for f in files:
            d = read_table(f)[["blind_id"] + RATING_COLS]
            for c in RATING_COLS:
                d[c] = pd.to_numeric(d[c], errors="coerce")
            d = d.merge(key, on="blind_id", how="left", validate="one_to_one")
            d["reader"] = f.stem.split("_", 1)[1]
            d["set"] = s
            frames.append(d)
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()


def load_errors(sets: list[str], root: Path = ROOT) -> pd.DataFrame:
    frames = []
    for s in sets:
        p = root / "ratings/error_tagging" / f"{s}_tagging.xlsx"
        if not p.exists():
            continue
        d = read_table(p)
        for c in ERROR_COLS:
            d[c] = pd.to_numeric(d[c], errors="coerce")
        d["set"] = s
        frames.append(d)
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()


# ---------- tables ----------
def mean_ratings(r: pd.DataFrame) -> pd.DataFrame:
    """Mean rating per condition and text type, plus an 'all' row."""
    by_type = r.groupby(["set", "pipeline", "type"])[RATING_COLS].mean()
    overall = r.groupby(["set", "pipeline"])[RATING_COLS].mean().assign(type="all").set_index("type", append=True)
    n = r.groupby(["set", "pipeline", "type"]).size().rename("n_ratings")
    out = pd.concat([by_type, overall]).join(n, how="left").round(2).reset_index()
    return out.sort_values(["set", "pipeline", "type"]).reset_index(drop=True)


def agreement(r: pd.DataFrame) -> pd.DataFrame:
    """Exact agreement and quadratic-weighted kappa for every pair of readers."""
    from sklearn.metrics import cohen_kappa_score

    rows = []
    for s, g in r.groupby("set"):
        for crit in RATING_COLS:
            wide = g.pivot_table(index="blind_id", columns="reader", values=crit)
            for a, b in combinations(wide.columns, 2):
                pair = wide[[a, b]].dropna()
                if len(pair) < 2:
                    continue
                x, y = pair[a].astype(int), pair[b].astype(int)
                kappa = np.nan
                if x.nunique() > 1 or y.nunique() > 1:
                    kappa = cohen_kappa_score(x, y, weights="quadratic", labels=[1, 2, 3, 4, 5])
                rows.append({"set": s, "criterion": crit, "reader_a": a, "reader_b": b, "n_items": len(pair),
                             "exact_agreement": round(float((x == y).mean()), 3),
                             "within_1": round(float(((x - y).abs() <= 1).mean()), 3),
                             "weighted_kappa": None if np.isnan(kappa) else round(float(kappa), 3)})
    return pd.DataFrame(rows)


def phase_comparison(r: pd.DataFrame) -> pd.DataFrame:
    """Each fine-tuned condition (B+) minus its Phase 1 counterpart (B), same texts, same set."""
    per_text = r.groupby(["set", "pipeline", "text_id"])[RATING_COLS].mean().reset_index()
    rows = []
    for s, g in per_text.groupby("set"):
        for cond in sorted(p for p in g["pipeline"].unique() if p.endswith("+")):
            base = cond[:-1]
            a, b = g[g.pipeline == base], g[g.pipeline == cond]
            m = a.merge(b, on="text_id", suffixes=("_base", "_tuned"))
            if m.empty:
                continue
            row = {"set": s, "condition": cond, "compared_with": base, "n_texts": len(m)}
            for c in RATING_COLS:
                row[f"{c}_base"] = round(m[f"{c}_base"].mean(), 2)
                row[f"{c}_tuned"] = round(m[f"{c}_tuned"].mean(), 2)
                row[f"{c}_change"] = round(m[f"{c}_tuned"].mean() - m[f"{c}_base"].mean(), 2)
            rows.append(row)
    return pd.DataFrame(rows)


def error_summary(e: pd.DataFrame) -> pd.DataFrame:
    e = e.copy()
    e["errors_total"] = e[ERROR_COLS].sum(axis=1, skipna=True)
    e["errors_trans"] = e[["term_trans", "name_trans", "num_trans"]].sum(axis=1, skipna=True)
    e["errors_simp"] = e[["term_simp", "name_simp", "num_simp"]].sum(axis=1, skipna=True)
    g = e.groupby(["set", "pipeline"])
    out = g[ERROR_COLS + ["errors_total", "errors_trans", "errors_simp"]].sum()
    out["n_outputs"] = g.size()
    out["errors_per_output"] = (out["errors_total"] / out["n_outputs"]).round(2)
    out["share_from_translation"] = (out["errors_trans"] / out["errors_total"].replace(0, np.nan)).round(3)
    return out.reset_index()


# ---------- decision gate ----------
def gate(r: pd.DataFrame, e: pd.DataFrame, g: dict) -> dict:
    missing = [k for k, v in g.items() if v is None]
    if missing:
        raise SystemExit("Fill these in config/gate.yaml (and commit) before running the gate: " + ", ".join(missing))
    res = {}
    e = e[~e["pipeline"].str.endswith("+")].copy()
    e["trans"] = e[["term_trans", "name_trans", "num_trans"]].sum(axis=1, skipna=True)
    e["simp"] = e[["term_simp", "name_simp", "num_simp"]].sum(axis=1, skipna=True)
    total = e["trans"].sum() + e["simp"].sum()
    share_t = float(e["trans"].sum() / total) if total else 0.0
    res["translation_error_share"] = round(share_t, 3)
    res["criterion_1_translation_errors"] = share_t > g["translation_error_share_min"]
    ab = e[e["pipeline"].isin(["A", "B"])]
    ab_total = ab["trans"].sum() + ab["simp"].sum()
    share_s = float(ab["simp"].sum() / ab_total) if ab_total else 0.0
    res["simplification_error_share_A_B"] = round(share_s, 3)
    a = r[(r["pipeline"] == "A") & (r["set"] == r["set"].iloc[0])]
    res["pipeline_A_mean_fluency"] = round(float(a["fluency"].mean()), 2)
    res["pipeline_A_mean_meaning"] = round(float(a["meaning_kept"].mean()), 2)
    res["criterion_2_weak_qwen_luganda"] = bool(
        res["pipeline_A_mean_fluency"] < g["pipeline_A_fluency_min"]
        or res["pipeline_A_mean_meaning"] < g["pipeline_A_meaning_min"]
        or share_s > g["simplification_error_share_min"])
    res["PHASE_2A_fine_tune_NLLB"] = "yes (always)"
    res["PHASE_2B_adapt_Qwen"] = "yes" if res["criterion_2_weak_qwen_luganda"] else "no"
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sets", nargs="+", required=True)
    ap.add_argument("--gate", action="store_true")
    a = ap.parse_args()
    out = ROOT / "results/tables"

    r, e = load_ratings(a.sets), load_errors(a.sets)
    if not r.empty:
        write_csv(mean_ratings(r), out / "ratings_by_condition.csv")
        write_csv(agreement(r), out / "reader_agreement.csv")
        pc = phase_comparison(r)
        if not pc.empty:
            write_csv(pc, out / "phase_comparison.csv")
        print(mean_ratings(r).to_string(index=False))
    if not e.empty:
        write_csv(error_summary(e), out / "errors_by_condition.csv")
        print(error_summary(e).to_string(index=False))
    if a.gate:
        res = gate(r, e, load_yaml("gate.yaml"))
        write_csv(pd.DataFrame([res]).T.reset_index().rename(columns={"index": "item", 0: "value"}), out / "gate_result.csv")
        for k, v in res.items():
            print(f"{k}: {v}")


if __name__ == "__main__":
    main()
