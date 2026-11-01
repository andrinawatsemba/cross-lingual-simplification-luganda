"""Make results/prototype_content.csv for the Streamlit app.

Takes the AI-basics texts, the outputs of the best condition (settings.yaml -> prototype.condition),
and the glossary terms found in each text. The column `checked` starts empty: a Luganda speaker
reviews each row, fixes the Luganda if needed, and writes `yes`. The app only shows `yes` rows.

  python -m src.build_prototype_content --output-file outputs/phase1/B.csv
"""
from __future__ import annotations

import argparse
import re

import pandas as pd

from .common import ROOT, read_csv, write_csv
from .error_tagging import load_glossary


def build(texts: pd.DataFrame, outputs: pd.DataFrame, glossary_df: pd.DataFrame) -> pd.DataFrame:
    gl = load_glossary(glossary_df)
    o = outputs.set_index("text_id")["output"]
    rows = []
    for _, t in texts[texts["type"] == "ai"].iterrows():
        if t["id"] not in o.index:
            continue
        terms = [f"{en} = {'; '.join(v)}" for en, v in gl if re.search(rf"\b{re.escape(en.lower())}\b", t["text"].lower())]
        rows.append({"text_id": t["id"], "topic": t["topic"], "english": t["text"], "luganda": o[t["id"]],
                     "key_terms": " | ".join(terms), "checked": ""})
    return pd.DataFrame(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--output-file", required=True)
    a = ap.parse_args()
    df = build(read_csv(ROOT / "data/test_texts/texts.csv"), read_csv(ROOT / a.output_file),
               read_csv(ROOT / "data/glossary/glossary.csv"))
    write_csv(df, ROOT / "results/prototype_content.csv")
    print(f"{len(df)} rows -> results/prototype_content.csv (mark checked rows with 'yes')")


if __name__ == "__main__":
    main()
