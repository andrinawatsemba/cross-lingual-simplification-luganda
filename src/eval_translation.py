"""BLEU and chrF++ on FLORES-200 (report 3.7.1), both directions. Needs a GPU (use Colab).

  python -m src.eval_translation --label baseline
  python -m src.eval_translation --label finetuned --finetuned

FLORES file: data/flores/flores_devtest.csv with columns en, lug (download the Luganda
devtest set yourself and save it in that format).
"""
from __future__ import annotations

import argparse

import pandas as pd
from sacrebleu.metrics import BLEU, CHRF

from .common import EN, LUG, ROOT, load_yaml, read_csv, write_csv


def score(hyps: list[str], refs: list[str]) -> dict:
    return {"BLEU": round(BLEU().corpus_score(hyps, [refs]).score, 2),
            "chrF++": round(CHRF(word_order=2).corpus_score(hyps, [refs]).score, 2)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", required=True)
    ap.add_argument("--finetuned", action="store_true")
    a = ap.parse_args()

    from .models import Translator

    cfg = load_yaml("settings.yaml")
    path = str(ROOT / cfg["models"]["nllb_finetuned"]) if a.finetuned else cfg["models"]["nllb"]
    tr = Translator(path, num_beams=cfg["generation"]["num_beams"])
    f = read_csv(ROOT / cfg["paths"]["flores"])
    rows = []
    for direction, (src, tgt, scol, tcol) in {"en->lug": (EN, LUG, "en", "lug"),
                                              "lug->en": (LUG, EN, "lug", "en")}.items():
        hyps = tr.translate_batch(list(f[scol]), src, tgt)
        rows.append({"model": a.label, "direction": direction, **score(hyps, list(f[tcol]))})
        print(rows[-1])
    write_csv(pd.DataFrame(rows), ROOT / "results/tables" / f"flores_{a.label}.csv")


if __name__ == "__main__":
    main()
