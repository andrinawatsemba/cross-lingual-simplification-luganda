"""Build blind rating sheets for readers (report 3.7.3).

Readers see: blind id, English source, Luganda output, and empty 1-5 columns.
They never see the pipeline. The answer key is written to a SEPARATE folder: never send it.

  # Phase 1 (30 texts, stratified by type, conditions from settings.yaml)
  python -m src.make_blind_sets --name phase1 --files outputs/phase1/A.csv outputs/phase1/B.csv outputs/phase1/C.csv

  # Phase 2: the SAME 30 texts, fine-tuned conditions + their Phase 1 counterparts
  python -m src.make_blind_sets --name phase2 --reuse-texts-from phase1 \
      --files outputs/phase2/B+.csv outputs/phase2/C+.csv outputs/phase1/B.csv outputs/phase1/C.csv
"""
from __future__ import annotations

import argparse

import pandas as pd

from .common import RATING_COLS, ROOT, load_yaml, read_csv, write_csv, write_xlsx


def pick_text_ids(outputs: pd.DataFrame, n_texts: int, seed: int) -> list[str]:
    """Stratified by text type so AI-basics and everyday texts keep their 2:1 balance."""
    texts = outputs.drop_duplicates("text_id")[["text_id", "type"]]
    frac = n_texts / len(texts)
    chosen: list[str] = []
    for _, g in texts.groupby("type"):
        k = min(round(len(g) * frac), len(g))
        chosen += g.sample(n=k, random_state=seed)["text_id"].tolist()
    return sorted(chosen)


def build_blind_set(outputs: pd.DataFrame, text_ids: list[str], seed: int, prefix: str = "B"):
    d = outputs[outputs["text_id"].isin(text_ids)].sample(frac=1, random_state=seed).reset_index(drop=True)
    d["blind_id"] = [f"{prefix}{i + 1:03d}" for i in range(len(d))]
    sheet = d[["blind_id", "source", "output"]].rename(
        columns={"source": "english_source", "output": "luganda_output"})
    for c in RATING_COLS:
        sheet[c] = ""
    sheet["comments"] = ""
    key = d[["blind_id", "text_id", "pipeline", "type"]]
    return sheet, key


def save_sheet(sheet: pd.DataFrame, path) -> None:
    write_xlsx(sheet, path, scale_cols=RATING_COLS, wrap_cols=["english_source", "luganda_output", "comments"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True, help="e.g. phase1 or phase2")
    ap.add_argument("--files", nargs="+", required=True, help="output CSVs of the conditions to rate")
    ap.add_argument("--n-texts", type=int)
    ap.add_argument("--reuse-texts-from", help="name of an earlier set whose text ids to reuse")
    ap.add_argument("--readers", type=int, default=2)
    ap.add_argument("--practice", type=int, help="number of practice items (default from settings)")
    a = ap.parse_args()

    cfg = load_yaml("settings.yaml")
    seed = cfg["seed"]
    outputs = pd.concat([read_csv(ROOT / f) for f in a.files], ignore_index=True)

    if a.reuse_texts_from:
        ids = sorted(read_csv(ROOT / "ratings/answer_key" / f"{a.reuse_texts_from}_answer_key.csv")["text_id"].unique())
    else:
        ids = pick_text_ids(outputs, a.n_texts or cfg["rating"]["n_texts"], seed)

    sheet, key = build_blind_set(outputs, ids, seed)
    out_dir = ROOT / "ratings/blind_sets" / a.name
    for i in range(1, a.readers + 1):
        save_sheet(sheet, out_dir / f"{a.name}_reader{i}_sheet.xlsx")
    write_csv(key, ROOT / "ratings/answer_key" / f"{a.name}_answer_key.csv")

    n_practice = a.practice if a.practice is not None else cfg["rating"]["practice_items"]
    if n_practice and not a.reuse_texts_from:
        rest = outputs[~outputs["text_id"].isin(ids)]
        if len(rest):
            p_sheet, p_key = build_blind_set(rest.sample(n=min(n_practice, len(rest)), random_state=seed),
                                             rest["text_id"].unique().tolist(), seed, prefix="P")
            save_sheet(p_sheet, out_dir / f"{a.name}_practice_sheet.xlsx")
            write_csv(p_key, ROOT / "ratings/answer_key" / f"{a.name}_practice_answer_key.csv")

    print(f"{len(sheet)} items for {a.readers} readers -> {out_dir}")
    print(f"Answer key (do NOT share): ratings/answer_key/{a.name}_answer_key.csv")


if __name__ == "__main__":
    main()
