"""Add a back_translation column (Luganda output -> English) to output files.
Used only for the warning checks. Needs NLLB, so run it on Colab.

  python -m src.backtranslate outputs/phase1/*.csv
"""
from __future__ import annotations

import argparse

from .common import EN, LUG, ROOT, load_yaml, read_csv, write_csv


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--finetuned", action="store_true", help="use fine-tuned NLLB (for Phase 2 files)")
    a = ap.parse_args()

    from .models import Translator

    cfg = load_yaml("settings.yaml")
    path = str(ROOT / cfg["models"]["nllb_finetuned"]) if a.finetuned else cfg["models"]["nllb"]
    tr = Translator(path, num_beams=cfg["generation"]["num_beams"])
    for f in a.files:
        df = read_csv(f)
        df["back_translation"] = [tr.translate(t, LUG, EN) if t else "" for t in df["output"]]
        write_csv(df, f)
        print("back-translated", f)


if __name__ == "__main__":
    main()
