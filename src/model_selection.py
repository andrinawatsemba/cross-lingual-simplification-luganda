"""Zero-shot translation of the model-selection items with each base model.

Kaggle only: loads NLLB or TranslateGemma on a GPU. Writes only under
outputs/model_selection/, plus a small .meta.json sidecar per model.
Saves after every item and resumes after a crash (same pattern as run_pipelines).

  python -m src.model_selection --models nllb
  python -m src.model_selection --models translategemma-4b
  python -m src.model_selection --models translategemma-12b   # 4-bit, optional
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from .common import EN, LUG, ROOT, read_csv, write_csv

NLLB_ID = "facebook/nllb-200-distilled-600M"

# name -> (HF model id, load in 4-bit)
GEMMA_MODELS = {
    "translategemma-4b": ("google/translategemma-4b-it", False),
    "translategemma-12b": ("google/translategemma-12b-it", True),
}

INPUT = "data/model_selection/items.csv"
OUT_DIR = "outputs/model_selection"
COLS = ["id", "english", "reference_lug", "output"]


class NllbRunner:
    """Base NLLB-200, greedy decoding (num_beams=1) so runs repeat."""

    def __init__(self, token: str | None = None):
        from .models import Translator

        self.model_id = NLLB_ID
        self.decoding = {"num_beams": 1, "do_sample": False, "max_new_tokens": 512}
        self.tr = Translator(NLLB_ID, num_beams=1, max_length=512)

    def translate(self, text: str) -> str:
        return self.tr.translate_batch([text], EN, LUG, batch_size=1)[0]


class TranslateGemmaRunner:
    """TranslateGemma via the chat template on its model card. Greedy decoding.

    The card uses bfloat16; T4 GPUs do not support bf16, so fp16 is used.
    Language codes: ISO 639-1. "en" for English, "lg" for Luganda (Luganda is
    not enumerated on the model card; "lg" is its ISO 639-1 code).
    """

    def __init__(self, name: str, model_id: str, load_in_4bit: bool = False,
                 token: str | None = None):
        import torch
        from transformers import AutoModelForImageTextToText, AutoProcessor

        self.name, self.model_id, self.torch = name, model_id, torch
        self.decoding = {"do_sample": False, "num_beams": 1, "max_new_tokens": 512,
                         "precision": "4bit-nf4-fp16" if load_in_4bit else "fp16"}
        self.processor = AutoProcessor.from_pretrained(model_id, token=token)
        kwargs: dict = {"device_map": "auto", "token": token}
        if load_in_4bit:
            from transformers import BitsAndBytesConfig

            kwargs["quantization_config"] = BitsAndBytesConfig(
                load_in_4bit=True, bnb_4bit_quant_type="nf4",
                bnb_4bit_compute_dtype=torch.float16)
        else:
            kwargs["torch_dtype"] = torch.float16
        self.model = AutoModelForImageTextToText.from_pretrained(model_id, **kwargs).eval()

    def translate(self, text: str) -> str:
        messages = [{"role": "user", "content": [{
            "type": "text", "source_lang_code": "en", "target_lang_code": "lg", "text": text,
        }]}]
        inputs = self.processor.apply_chat_template(
            messages, tokenize=True, add_generation_prompt=True,
            return_dict=True, return_tensors="pt",
        ).to(self.model.device, dtype=self.torch.float16)
        input_len = len(inputs["input_ids"][0])
        with self.torch.inference_mode():
            generation = self.model.generate(**inputs, do_sample=False, max_new_tokens=512)
        return self.processor.decode(generation[0][input_len:], skip_special_tokens=True).strip()


def make_runner(name: str, token: str | None = None):
    if name == "nllb":
        return NllbRunner()
    if name in GEMMA_MODELS:
        model_id, four_bit = GEMMA_MODELS[name]
        return TranslateGemmaRunner(name, model_id, load_in_4bit=four_bit, token=token)
    raise SystemExit(f"Unknown model: {name}. Choose from nllb, {', '.join(GEMMA_MODELS)}")


def _versions() -> dict:
    out = {"python": sys.version.split()[0], "platform": platform.platform()}
    for mod in ("torch", "transformers", "accelerate", "sentencepiece", "huggingface_hub", "bitsandbytes"):
        try:
            out[mod] = __import__(mod).__version__
        except Exception:
            out[mod] = None
    return out


def _revision(model_id: str, token: str | None) -> str | None:
    try:
        from huggingface_hub import model_info

        return model_info(model_id, token=token).sha
    except Exception:
        return None


def _write_meta(path: Path, runner, token: str | None) -> None:
    meta = {
        "model": path.stem,
        "model_id": runner.model_id,
        "revision": _revision(runner.model_id, token),
        "decoding": runner.decoding,
        "items": INPUT,
        "created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "versions": _versions(),
    }
    path.with_suffix(".meta.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")


def run_model(name: str, texts: pd.DataFrame, out_path: Path, token: str | None = None) -> None:
    done = read_csv(out_path) if out_path.exists() else pd.DataFrame(columns=COLS)
    seen = set(done["id"])
    rows = done.to_dict("records")
    todo = texts[~texts["id"].isin(seen)]
    if len(todo) < len(texts):
        print(f"[{name}] resuming: {len(seen)} already done")
    if todo.empty:
        print(f"[{name}] nothing to do")
        return

    runner = make_runner(name, token)
    _write_meta(out_path, runner, token)
    for _, r in todo.iterrows():
        output = runner.translate(r["english"])
        rows.append({"id": r["id"], "english": r["english"],
                     "reference_lug": r["reference_lug"], "output": output})
        write_csv(pd.DataFrame(rows, columns=COLS), out_path)
        print(f"[{name}] {r['id']} done ({len(rows)}/{len(texts)})")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--models", nargs="+", default=["nllb", "translategemma-4b"],
                    choices=["nllb", *GEMMA_MODELS, "all"])
    ap.add_argument("--limit", type=int, help="only the first N items (quick test)")
    a = ap.parse_args()

    items_path = ROOT / INPUT
    if not items_path.exists():
        raise SystemExit(f"Missing {INPUT}.")
    texts = read_csv(items_path)
    if a.limit:
        texts = texts.head(a.limit)
    if texts.empty:
        raise SystemExit(f"No items in {INPUT}.")

    names = ["nllb", *GEMMA_MODELS] if "all" in a.models else a.models
    token = os.environ.get("HF_TOKEN")  # gated TranslateGemma only; never printed

    for name in names:
        out_path = ROOT / OUT_DIR / f"{name}.csv"
        print(f"[{name}] output: {out_path.relative_to(ROOT)}")
        run_model(name, texts, out_path, token)


if __name__ == "__main__":
    main()
