"""Error-tagging sheet with automatic HINTS (report 3.7.4).

For every output it lists glossary terms, names and numbers from the English source that
it could NOT find in the Luganda output. These are only hints: Luganda words change form
(prefixes), so a human reads each row and enters the real counts.

You fill in six count columns per output:
  term_trans / term_simp   wrong or missing key term, caused by the translation / simplification step
  name_trans / name_simp   lost or changed name
  num_trans  / num_simp    wrong or lost number
Pipeline A has one model doing both jobs: record its errors under *_simp.
Pipeline T (control) has no simplification step: only *_trans.

  python -m src.error_tagging --name phase1 --files outputs/phase1/A.csv outputs/phase1/B.csv ...
"""
from __future__ import annotations

import argparse
import re

import pandas as pd

from .common import ERROR_COLS, ROOT, find_names, find_numbers, norm, read_csv, write_xlsx


def load_glossary(df: pd.DataFrame) -> list[tuple[str, list[str]]]:
    """Rows with a Luganda rendering. Several accepted renderings: separate with ';'."""
    out = []
    for _, r in df.iterrows():
        variants = [v.strip() for v in r["luganda"].split(";") if v.strip()]
        if r["term_en"].strip() and variants:
            out.append((r["term_en"].strip(), variants))
    return out


def auto_hints(source: str, output: str, glossary: list[tuple[str, list[str]]]) -> dict:
    out_norm = norm(output)
    src_low = source.lower()
    terms = []
    for term, variants in glossary:
        if re.search(rf"\b{re.escape(term.lower())}\b", src_low):
            if not any(norm(v) in out_norm for v in variants):
                terms.append(term)
    out_nums = set(find_numbers(output))
    out_low = output.lower()
    return {
        "auto_missing_terms": "; ".join(terms),
        "auto_missing_names": "; ".join(sorted({n for n in find_names(source) if n.lower() not in out_low})),
        "auto_missing_numbers": "; ".join(n for n in find_numbers(source) if n not in out_nums),
    }


def build_sheet(outputs: pd.DataFrame, glossary_df: pd.DataFrame) -> pd.DataFrame:
    gl = load_glossary(glossary_df)
    rows = []
    for _, r in outputs.iterrows():
        rows.append({
            "text_id": r["text_id"], "pipeline": r["pipeline"], "type": r["type"],
            "source": r["source"], "intermediate": r.get("intermediate", ""), "output": r["output"],
            **auto_hints(r["source"], r["output"], gl),
            **{c: "" for c in ERROR_COLS}, "notes": "",
        })
    return pd.DataFrame(rows).sort_values(["text_id", "pipeline"]).reset_index(drop=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True)
    ap.add_argument("--files", nargs="+", required=True)
    ap.add_argument("--glossary", default="data/glossary/glossary.csv")
    a = ap.parse_args()
    outputs = pd.concat([read_csv(ROOT / f) for f in a.files], ignore_index=True)
    sheet = build_sheet(outputs, read_csv(ROOT / a.glossary))
    path = ROOT / "ratings/error_tagging" / f"{a.name}_tagging.xlsx"
    write_xlsx(sheet, path, wrap_cols=["source", "intermediate", "output", "notes"])
    print(f"{len(sheet)} rows -> {path}")


if __name__ == "__main__":
    main()
