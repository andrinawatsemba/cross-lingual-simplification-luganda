"""Phase 2A: fine-tune NLLB-200 (distilled 600M) on public English-Luganda pairs, both directions.
Run on Colab (T4). Uses Adafactor to fit in memory.

  python -m src.finetune_nllb --max-train 2000 --epochs 1   # quick smoke test first
  python -m src.finetune_nllb                                # full run -> models/nllb-lug-ft

Needs data/parallel/train.csv and val.csv (from prepare_parallel.py).
"""
from __future__ import annotations

import argparse

import torch
from transformers import (AutoModelForSeq2SeqLM, AutoTokenizer, DataCollatorForSeq2Seq,
                          EarlyStoppingCallback, Seq2SeqTrainer, Seq2SeqTrainingArguments, set_seed)

from .common import EN, LUG, ROOT, load_yaml, read_csv


class PairDataset(torch.utils.data.Dataset):
    def __init__(self, items):
        self.items = items

    def __len__(self):
        return len(self.items)

    def __getitem__(self, i):
        return self.items[i]


def encode(df, tok, max_len: int):
    """Both directions: en->lug and lug->en. Target language token goes at the start of the labels."""
    items = []
    for src_col, tgt_col, src_lang, tgt_lang in (("en", "lug", EN, LUG), ("lug", "en", LUG, EN)):
        tok.src_lang, tok.tgt_lang = src_lang, tgt_lang
        enc = tok(list(df[src_col]), text_target=list(df[tgt_col]), max_length=max_len, truncation=True)
        items += [{"input_ids": enc["input_ids"][i], "attention_mask": enc["attention_mask"][i],
                   "labels": enc["labels"][i]} for i in range(len(df))]
    return PairDataset(items)


def main():
    cfg = load_yaml("settings.yaml")
    ft = cfg["finetune_nllb"]
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-train", type=int)
    ap.add_argument("--epochs", type=int, default=ft["epochs"])
    a = ap.parse_args()
    set_seed(cfg["seed"])

    tok = AutoTokenizer.from_pretrained(cfg["models"]["nllb"])
    model = AutoModelForSeq2SeqLM.from_pretrained(cfg["models"]["nllb"])
    train = read_csv(ROOT / cfg["paths"]["parallel_train"])
    val = read_csv(ROOT / cfg["paths"]["parallel_val"])
    if a.max_train:
        train, val = train.head(a.max_train), val.head(min(len(val), 200))

    out_dir = str(ROOT / cfg["models"]["nllb_finetuned"])
    args = Seq2SeqTrainingArguments(
        output_dir=out_dir + "_checkpoints", num_train_epochs=a.epochs,
        per_device_train_batch_size=ft["batch_size"], per_device_eval_batch_size=ft["batch_size"],
        gradient_accumulation_steps=ft["grad_accum"], learning_rate=ft["learning_rate"],
        optim="adafactor", fp16=torch.cuda.is_available(), warmup_ratio=0.03,
        eval_strategy="epoch", save_strategy="epoch", load_best_model_at_end=True,
        metric_for_best_model="eval_loss", greater_is_better=False, save_total_limit=2,
        logging_steps=50, report_to="none", seed=cfg["seed"])
    trainer = Seq2SeqTrainer(
        model=model, args=args, train_dataset=encode(train, tok, ft["max_length"]),
        eval_dataset=encode(val, tok, ft["max_length"]),
        data_collator=DataCollatorForSeq2Seq(tok, model=model),
        callbacks=[EarlyStoppingCallback(early_stopping_patience=ft["patience"])])
    trainer.train()
    trainer.save_model(out_dir)
    tok.save_pretrained(out_dir)
    print("saved fine-tuned NLLB to", out_dir)


if __name__ == "__main__":
    main()
