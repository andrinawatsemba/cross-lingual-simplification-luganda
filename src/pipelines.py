"""The four pipelines (report Table 3.1). Each takes the English text and returns
(final_output, intermediate). The intermediate text is saved so errors can later be traced
to the step that caused them (needed for the decision gate).

  T  control              NLLB translates. No simplification.
  A  direct               Qwen simplifies and writes Luganda in one step.
  B  translate, simplify  NLLB translates, then Qwen simplifies the Luganda.
  C  simplify, translate  Qwen simplifies in English, then NLLB translates.

Phase 2 uses the same functions with a fine-tuned model swapped in (T+, B+, C+, A+).
`tr` needs .translate(text, src, tgt); `gen` needs .chat(system, user). Fakes work too (see tests).
"""
from __future__ import annotations

from .common import EN, LUG


def _task(P: dict, key: str, text: str) -> str:
    return P["tasks"][key].format(rules=P["rules"].strip(), text=text)


def run_T(text, tr, gen, P):
    return tr.translate(text, EN, LUG), ""


def run_A(text, tr, gen, P):
    return gen.chat(P["system"], _task(P, "A", text)), ""


def run_B(text, tr, gen, P):
    luganda = tr.translate(text, EN, LUG)
    return gen.chat(P["system"], _task(P, "B", luganda)), luganda


def run_C(text, tr, gen, P):
    english = gen.chat(P["system"], _task(P, "C", text))
    return tr.translate(english, EN, LUG), english


PIPELINES = {"T": run_T, "A": run_A, "B": run_B, "C": run_C}

# (needs NLLB, needs Qwen)
NEEDS = {"T": (True, False), "A": (False, True), "B": (True, True), "C": (True, True)}

# Phase 2: which model is the fine-tuned one. A+ uses the QLoRA Qwen; the rest use fine-tuned NLLB.
TUNED = {"T": "nllb", "B": "nllb", "C": "nllb", "A": "qwen"}
