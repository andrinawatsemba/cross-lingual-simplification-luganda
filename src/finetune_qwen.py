"""Phase 2B: QLoRA fine-tune of Qwen2.5 on the simplification pairs. Only run if the decision gate says so.
Run on Colab (T4). The training prompt is the SAME pipeline-A prompt (config/prompts.yaml), so A+ uses it unchanged.

  python -m src.finetune_qwen

Needs data/simplification_pairs/pairs_clean.csv (run overlap_check.py on pairs.csv first),
columns: english_source, luganda_simple.
"""
from __future__ import annotations

import argparse

import torch
from transformers import (AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig, Trainer,
                          TrainingArguments, set_seed)

from .common import ROOT, load_yaml, read_csv


def build_example(tok, P: dict, source: str, target: str, max_len: int) -> dict:
    """Loss is computed on the Luganda answer only (prompt tokens are masked with -100)."""
    user = P["tasks"]["A"].format(rules=P["rules"].strip(), text=source)
    msgs = [{"role": "system", "content": P["system"]}, {"role": "user", "content": user}]
    prompt = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
    p_ids = tok(prompt, add_special_tokens=False)["input_ids"]
    a_ids = tok(target + tok.eos_token, add_special_tokens=False)["input_ids"]
    ids = (p_ids + a_ids)[:max_len]
    labels = ([-100] * len(p_ids) + a_ids)[:max_len]
    return {"input_ids": ids, "attention_mask": [1] * len(ids), "labels": labels}


class Rows(torch.utils.data.Dataset):
    def __init__(self, rows):
        self.rows = rows

    def __len__(self):
        return len(self.rows)

    def __getitem__(self, i):
        return self.rows[i]


def collate(tok):
    def fn(batch):
        n = max(len(b["input_ids"]) for b in batch)
        pad = tok.pad_token_id
        return {
            "input_ids": torch.tensor([b["input_ids"] + [pad] * (n - len(b["input_ids"])) for b in batch]),
            "attention_mask": torch.tensor([b["attention_mask"] + [0] * (n - len(b["attention_mask"])) for b in batch]),
            "labels": torch.tensor([b["labels"] + [-100] * (n - len(b["labels"])) for b in batch]),
        }
    return fn


def main():
    cfg, P = load_yaml("settings.yaml"), load_yaml("prompts.yaml")
    ft = cfg["finetune_qwen"]
    ap = argparse.ArgumentParser()
    ap.add_argument("--pairs", default="data/simplification_pairs/pairs_clean.csv")
    ap.add_argument("--epochs", type=int, default=ft["epochs"])
    a = ap.parse_args()
    set_seed(cfg["seed"])

    from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training

    tok = AutoTokenizer.from_pretrained(cfg["models"]["qwen"])
    model = AutoModelForCausalLM.from_pretrained(
        cfg["models"]["qwen"], device_map="auto",
        quantization_config=BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                                               bnb_4bit_compute_dtype=torch.float16))
    model = prepare_model_for_kbit_training(model)
    model = get_peft_model(model, LoraConfig(
        r=ft["lora_r"], lora_alpha=ft["lora_alpha"], lora_dropout=ft["lora_dropout"], task_type="CAUSAL_LM",
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]))
    model.print_trainable_parameters()

    pairs = read_csv(ROOT / a.pairs).sample(frac=1, random_state=cfg["seed"]).reset_index(drop=True)
    n_val = max(10, int(0.1 * len(pairs)))
    rows = [build_example(tok, P, r["english_source"], r["luganda_simple"], ft["max_length"])
            for _, r in pairs.iterrows()]
    out_dir = str(ROOT / cfg["models"]["qwen_adapter"])
    args = TrainingArguments(
        output_dir=out_dir + "_checkpoints", num_train_epochs=a.epochs,
        per_device_train_batch_size=ft["batch_size"], per_device_eval_batch_size=ft["batch_size"],
        gradient_accumulation_steps=ft["grad_accum"], learning_rate=ft["learning_rate"],
        optim="paged_adamw_8bit", fp16=True, warmup_ratio=0.05, lr_scheduler_type="cosine",
        eval_strategy="epoch", save_strategy="epoch", load_best_model_at_end=True,
        metric_for_best_model="eval_loss", greater_is_better=False, save_total_limit=2,
        logging_steps=10, report_to="none", seed=cfg["seed"], remove_unused_columns=False)
    trainer = Trainer(model=model, args=args, train_dataset=Rows(rows[n_val:]), eval_dataset=Rows(rows[:n_val]),
                      data_collator=collate(tok))
    trainer.train()
    model.save_pretrained(out_dir)
    tok.save_pretrained(out_dir)
    print("saved LoRA adapter to", out_dir)


if __name__ == "__main__":
    main()
