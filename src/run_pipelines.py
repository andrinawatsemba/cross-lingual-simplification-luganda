"""Run the pipelines on the test texts and save every output.

  python -m src.run_pipelines --phase 1 --pilot        # pilot texts (data/pilot_texts/pilot.csv) -> outputs/pilot/
  python -m src.run_pipelines --phase 1                # the 60 test texts (data/test_texts/texts.csv) -> outputs/phase1/{T,A,B,C}.csv
  python -m src.run_pipelines --phase 2                # T+, B+, C+    -> outputs/phase2/
  python -m src.run_pipelines --phase 2 --pipelines A  # A+ (only if Phase 2B was done)

Safe to stop and restart (Colab disconnects): finished texts are skipped.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from .common import ROOT, load_yaml, read_csv, write_csv
from .pipelines import NEEDS, PIPELINES, TUNED


class ModelCache:
    """Loads each model once; frees the Qwen model when a different one is needed."""

    def __init__(self, cfg: dict):
        self.cfg, self.tr, self.gen = cfg, {}, {}

    def translator(self, tuned: bool):
        from .models import Translator

        m = self.cfg["models"]
        path = str(ROOT / m["nllb_finetuned"]) if tuned else m["nllb"]
        if path not in self.tr:
            self.tr[path] = Translator(path, num_beams=self.cfg["generation"]["num_beams"])
        return self.tr[path]

    def generator(self, tuned: bool):
        from .models import Generator

        m = self.cfg["models"]
        key = str(ROOT / m["qwen_adapter"]) if tuned else "base"
        if key not in self.gen:
            self.gen.clear()  # free GPU memory before loading the other Qwen version
            try:
                import torch
                torch.cuda.empty_cache()
            except Exception:
                pass
            self.gen[key] = Generator(m["qwen"], adapter_path=key if tuned else None,
                                      load_in_4bit=m["qwen_4bit"],
                                      max_new_tokens=self.cfg["generation"]["max_new_tokens"])
        return self.gen[key]


def run_one(pipeline: str, phase: int, texts: pd.DataFrame, cache: ModelCache, P: dict, out_path: Path):
    label = pipeline if phase == 1 else pipeline + "+"
    needs_tr, needs_gen = NEEDS[pipeline]
    tuned = phase == 2
    tr = cache.translator(tuned and TUNED[pipeline] == "nllb") if needs_tr else None
    gen = cache.generator(tuned and TUNED[pipeline] == "qwen") if needs_gen else None

    done = read_csv(out_path) if out_path.exists() else pd.DataFrame(
        columns=["text_id", "type", "pipeline", "phase", "source", "intermediate", "output"])
    seen = set(done["text_id"])
    rows = done.to_dict("records")
    for _, r in texts.iterrows():
        if r["id"] in seen:
            continue
        output, middle = PIPELINES[pipeline](r["text"], tr, gen, P)
        rows.append({"text_id": r["id"], "type": r["type"], "pipeline": label, "phase": str(phase),
                     "source": r["text"], "intermediate": middle, "output": output})
        write_csv(pd.DataFrame(rows), out_path)  # save after every text
        print(f"[{label}] {r['id']} done ({len(rows)}/{len(texts)})")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", type=int, choices=[1, 2], required=True)
    ap.add_argument("--pipelines", nargs="+", choices=list(PIPELINES))
    ap.add_argument("--pilot", action="store_true",
                    help="use the separate pilot texts (data/pilot_texts/pilot.csv); saves to outputs/pilot/")
    ap.add_argument("--limit", type=int, help="only the first N texts (quick test)")
    a = ap.parse_args()

    cfg, P = load_yaml("settings.yaml"), load_yaml("prompts.yaml")
    src = cfg["paths"].get("pilot_texts", "data/pilot_texts/pilot.csv") if a.pilot else cfg["paths"]["texts"]
    if not (ROOT / src).exists():
        raise SystemExit(f"Missing {src}. Create it first (see README).")
    texts = read_csv(ROOT / src)
    if a.limit:
        texts = texts.head(a.limit)
    if texts.empty:
        raise SystemExit(f"No texts to run. Fill {src} first.")

    default = ["T", "A", "B", "C"] if a.phase == 1 else ["T", "B", "C"]
    folder = "pilot" if a.pilot else f"phase{a.phase}"
    cache = ModelCache(cfg)
    for p in a.pipelines or default:
        label = p if a.phase == 1 else p + "+"
        run_one(p, a.phase, texts, cache, P, ROOT / "outputs" / folder / f"{label}.csv")


if __name__ == "__main__":
    main()
