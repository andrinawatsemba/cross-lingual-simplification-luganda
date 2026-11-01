"""Model wrappers. Needs a GPU for sensible speed (use Google Colab). Imports are lazy so
the rest of the repo works on a laptop without torch/transformers installed."""
from __future__ import annotations

from .common import EN, LUG, split_sentences


class Translator:
    """NLLB-200 (base or fine-tuned) translating English <-> Luganda."""

    def __init__(self, model_path: str, num_beams: int = 4, max_length: int = 256):
        import torch
        from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

        self.torch = torch
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.num_beams, self.max_length = num_beams, max_length
        self.tok = AutoTokenizer.from_pretrained(model_path)
        dtype = torch.float16 if self.device == "cuda" else torch.float32
        self.model = AutoModelForSeq2SeqLM.from_pretrained(model_path, torch_dtype=dtype).to(self.device).eval()

    def translate_batch(self, texts: list[str], src: str = EN, tgt: str = LUG, batch_size: int = 16) -> list[str]:
        self.tok.src_lang = src
        tgt_id = self.tok.convert_tokens_to_ids(tgt)
        out: list[str] = []
        for i in range(0, len(texts), batch_size):
            enc = self.tok(texts[i:i + batch_size], return_tensors="pt", padding=True,
                           truncation=True, max_length=self.max_length).to(self.device)
            with self.torch.no_grad():
                gen = self.model.generate(**enc, forced_bos_token_id=tgt_id,
                                          num_beams=self.num_beams, max_new_tokens=self.max_length)
            out += self.tok.batch_decode(gen, skip_special_tokens=True)
        return out

    def translate(self, text: str, src: str = EN, tgt: str = LUG) -> str:
        """Translate a paragraph sentence by sentence (NLLB works best on single sentences)."""
        return " ".join(self.translate_batch(split_sentences(text), src, tgt))


class Generator:
    """Qwen2.5 instruct model, optionally with a QLoRA adapter. Greedy decoding."""

    def __init__(self, model_name: str, adapter_path: str | None = None,
                 load_in_4bit: bool = False, max_new_tokens: int = 400):
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

        self.torch = torch
        self.max_new_tokens = max_new_tokens
        self.tok = AutoTokenizer.from_pretrained(model_name)
        kwargs: dict = {"device_map": "auto"}
        if load_in_4bit:
            kwargs["quantization_config"] = BitsAndBytesConfig(
                load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_compute_dtype=torch.float16)
        else:
            kwargs["torch_dtype"] = torch.float16 if torch.cuda.is_available() else torch.float32
        self.model = AutoModelForCausalLM.from_pretrained(model_name, **kwargs)
        if adapter_path:
            from peft import PeftModel

            self.model = PeftModel.from_pretrained(self.model, adapter_path)
        self.model.eval()

    def chat(self, system: str, user: str) -> str:
        messages = [{"role": "system", "content": system}, {"role": "user", "content": user}]
        prompt = self.tok.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        enc = self.tok(prompt, return_tensors="pt").to(self.model.device)
        with self.torch.no_grad():
            out = self.model.generate(**enc, max_new_tokens=self.max_new_tokens, do_sample=False)
        return self.tok.decode(out[0][enc["input_ids"].shape[1]:], skip_special_tokens=True).strip()
