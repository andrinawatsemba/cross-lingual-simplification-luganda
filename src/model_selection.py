"""Zero-shot translation of the model-selection items with each base model.

Kaggle only: loads NLLB or TranslateGemma on a GPU. Writes only under
outputs/model_selection/, plus a small .meta.json sidecar per model.
Saves after every item and resumes after a crash (same pattern as run_pipelines).
Rows with an empty output are retried on resume.

  python -m src.model_selection --models nllb
  python -m src.model_selection --models translategemma-4b
  python -m src.model_selection --models translategemma-12b   # 4-bit, optional

Debug one item (prints the rendered prompt, token counts and raw generated ids):

  python -m src.model_selection --debug translategemma-4b --item SEL01 --target lg
  python -m src.model_selection --debug translategemma-4b --item SEL01 --target es --precision fp16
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
MAX_NEW_TOKENS = 512

# name -> (HF model id, default precision)
# "4bit" = nf4 weights with fp16 compute (fits a T4). fp16 is NOT the default:
# Gemma 3 in fp16 is a known failure mode (empty or <pad> outputs), and the
# first Kaggle run produced an empty output for all 30 items in fp16.
GEMMA_MODELS = {
    "translategemma-4b": ("google/translategemma-4b-it", "4bit"),
    "translategemma-12b": ("google/translategemma-12b-it", "4bit"),
}

INPUT = "data/model_selection/items.csv"
OUT_DIR = "outputs/model_selection"
COLS = ["id", "english", "reference_lug", "output"]


class NllbRunner:
    """Base NLLB-200, greedy decoding (num_beams=1) so runs repeat."""

    def __init__(self, token: str | None = None):
        from .models import Translator

        self.model_id = NLLB_ID
        self.decoding = {"num_beams": 1, "do_sample": False, "max_new_tokens": MAX_NEW_TOKENS}
        self.tr = Translator(NLLB_ID, num_beams=1, max_length=MAX_NEW_TOKENS)

    def translate(self, text: str) -> str:
        return self.tr.translate_batch([text], EN, LUG, batch_size=1)[0]


class TranslateGemmaRunner:
    """TranslateGemma via the chat template on its model card. Greedy decoding.

    precision: "4bit" (default; nf4 weights, fp16 compute), "fp16" or "bf16".
    The card uses bf16; whether bf16 works on a T4 is unverified.

    Language codes are ISO 639-1: "en" for English, "lg" for Luganda. The card
    does not enumerate the languages, so --debug checks the code on a
    high-resource pair (es) too.
    """

    def __init__(self, name: str, model_id: str, precision: str = "4bit",
                 token: str | None = None):
        import torch
        from transformers import AutoModelForImageTextToText, AutoProcessor

        self.name, self.model_id, self.torch = name, model_id, torch
        self.precision = precision
        self.input_dtype = torch.bfloat16 if precision == "bf16" else torch.float16
        self.decoding = {"do_sample": False, "num_beams": 1, "max_new_tokens": MAX_NEW_TOKENS,
                         "precision": "4bit-nf4-fp16" if precision == "4bit" else precision}
        self.processor = AutoProcessor.from_pretrained(model_id, token=token)
        kwargs: dict = {"device_map": "auto", "token": token}
        if precision == "4bit":
            from transformers import BitsAndBytesConfig

            kwargs["quantization_config"] = BitsAndBytesConfig(
                load_in_4bit=True, bnb_4bit_quant_type="nf4",
                bnb_4bit_compute_dtype=torch.float16)
        else:
            kwargs["torch_dtype"] = self.input_dtype
        self.model = AutoModelForImageTextToText.from_pretrained(model_id, **kwargs).eval()

    @staticmethod
    def _messages(text: str, target: str) -> list:
        return [{"role": "user", "content": [{
            "type": "text", "source_lang_code": "en", "target_lang_code": target, "text": text,
        }]}]

    def _encode(self, messages: list):
        inputs = self.processor.apply_chat_template(
            messages, tokenize=True, add_generation_prompt=True,
            return_dict=True, return_tensors="pt")
        return inputs.to(self.model.device, dtype=self.input_dtype)

    def _generate(self, inputs):
        with self.torch.inference_mode():
            return self.model.generate(**inputs, do_sample=False, max_new_tokens=MAX_NEW_TOKENS)

    def translate(self, text: str, target: str = "lg") -> str:
        inputs = self._encode(self._messages(text, target))
        input_len = int(inputs["input_ids"].shape[1])
        generation = self._generate(inputs)
        return self.processor.decode(generation[0][input_len:], skip_special_tokens=True).strip()

    def debug(self, text: str, target: str = "lg") -> dict:
        """One item with everything needed to diagnose an empty output."""
        messages = self._messages(text, target)
        prompt = self.processor.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=True)
        inputs = self._encode(messages)
        input_len = int(inputs["input_ids"].shape[1])
        generation = self._generate(inputs)
        ids = generation[0].tolist()
        return {
            "prompt": prompt,
            "n_input": input_len,
            "new_ids": ids[input_len:],
            "decoded_all": self.processor.decode(generation[0][input_len:], skip_special_tokens=False),
            "decoded_skip": self.processor.decode(generation[0][input_len:], skip_special_tokens=True),
            "dtype": str(next(self.model.parameters()).dtype),
        }


def make_runner(name: str, token: str | None = None, precision: str | None = None):
    if name == "nllb":
        return NllbRunner()
    if name in GEMMA_MODELS:
        model_id, default_precision = GEMMA_MODELS[name]
        return TranslateGemmaRunner(name, model_id, precision=precision or default_precision,
                                    token=token)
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
    meta_path = path.with_suffix(".meta.json")
    meta_path.parent.mkdir(parents=True, exist_ok=True)
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")


def print_debug(d: dict) -> None:
    print("=== prompt (repr; exactly what apply_chat_template produces) ===")
    print(repr(d["prompt"]))
    print(f"=== input token count: {d['n_input']} ===")
    new = d["new_ids"]
    shown = new if len(new) <= 40 else f"{new[:40]} ... ({len(new)} new tokens)"
    print(f"=== raw generated token ids (new only): {shown} ===")
    print("=== decoded, skip_special_tokens=False ===")
    print(repr(d["decoded_all"]))
    print("=== decoded, skip_special_tokens=True ===")
    print(repr(d["decoded_skip"]))
    print(f"=== model weight dtype: {d['dtype']} ===")


def _warn_empty(name: str, outputs: list[str]) -> None:
    empties = sum(1 for o in outputs if not str(o).strip())
    if outputs and empties / len(outputs) > 0.1:
        print(f"[{name}] WARNING: {empties}/{len(outputs)} outputs are empty "
              f"({empties / len(outputs):.0%}). Run the notebook debug cell "
              f"before trusting this model's numbers.")


def run_model(name: str, texts: pd.DataFrame, out_path: Path, token: str | None = None,
              runner=None) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    done = read_csv(out_path) if out_path.exists() else pd.DataFrame(columns=COLS)
    done = done[done["output"].fillna("").str.strip() != ""]  # empty outputs are retried
    seen = set(done["id"])
    rows = done.to_dict("records")
    todo = texts[~texts["id"].isin(seen)]
    if len(todo) < len(texts):
        print(f"[{name}] resuming: {len(seen)} of {len(texts)} already done "
              f"(empty outputs are retried)")
    if todo.empty:
        _warn_empty(name, done["output"].tolist())
        print(f"[{name}] nothing to do")
        return

    if runner is None:
        runner = make_runner(name, token)
        _write_meta(out_path, runner, token)
    for _, r in todo.iterrows():
        output = runner.translate(r["english"])
        if not str(output).strip():
            print(f"[{name}] WARNING: empty output for {r['id']}")
        rows.append({"id": r["id"], "english": r["english"],
                     "reference_lug": r["reference_lug"], "output": output})
        write_csv(pd.DataFrame(rows, columns=COLS), out_path)
        print(f"[{name}] {r['id']} done ({len(rows)}/{len(texts)})")
    _warn_empty(name, [row["output"] for row in rows])


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--models", nargs="+", default=["nllb", "translategemma-4b"],
                    choices=["nllb", *GEMMA_MODELS, "all"])
    ap.add_argument("--debug", metavar="MODEL", choices=["nllb", *GEMMA_MODELS],
                    help="translate ONE item and print the prompt and raw token ids")
    ap.add_argument("--item", default="SEL01", help="item id for --debug")
    ap.add_argument("--target", default="lg", help="target language code for --debug (lg, es, ...)")
    ap.add_argument("--precision", choices=["fp16", "bf16", "4bit"], default=None,
                    help="TranslateGemma only; default is 4bit")
    ap.add_argument("--limit", type=int, help="only the first N items (quick test)")
    a = ap.parse_args()

    items_path = ROOT / INPUT
    if not items_path.exists():
        raise SystemExit(f"Missing {INPUT}.")
    token = os.environ.get("HF_TOKEN")  # gated TranslateGemma only; never printed

    if a.debug:
        texts = read_csv(items_path)
        match = texts[texts["id"] == a.item]
        if match.empty:
            raise SystemExit(f"No item {a.item} in {INPUT}.")
        runner = make_runner(a.debug, token, a.precision)
        print_debug(runner.debug(match.iloc[0]["english"], target=a.target))
        return

    texts = read_csv(items_path)
    if a.limit:
        texts = texts.head(a.limit)
    if texts.empty:
        raise SystemExit(f"No items in {INPUT}.")

    names = ["nllb", *GEMMA_MODELS] if "all" in a.models else a.models
    for name in names:
        out_path = ROOT / OUT_DIR / f"{name}.csv"
        print(f"[{name}] output: {out_path.relative_to(ROOT)}")
        run_model(name, texts, out_path, token)


if __name__ == "__main__":
    main()
