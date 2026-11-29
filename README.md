# Cross-Lingual Knowledge Simplification Using NLP: A Luganda Case Study

Most introductory material on technical subjects is written in English. Translating it into a low-resource language like Luganda is a start, but raw machine translation often garbles technical terms and does not explain hard ideas. This project asks how to turn English technical knowledge into Luganda that people can actually understand, and how to keep a human in charge of what learners see.

Luganda and introductory AI content are the case study. The goal is a workflow and a set of resources that could be reused for other languages and subjects.

**Soma, the learner site:** https://soma-learn.pages.dev/ (a small AI-basics course: 3 modules, 18 lessons, in simple English and approved Luganda)

> **Trust rule:** no machine-written text reaches learners unless a Luganda-speaking reviewer has edited and approved it. Only rows marked `approved`, with non-empty approved Luganda, are ever shown or exported.

**Author:** Andrina Watsemba, BSc Data Science and Analytics, Uganda Christian University (UCU).

---

## Status at a glance

| Area | Status |
| --- | --- |
| Four drafting pipelines (T, A, B, C), 10-text pilot | Done |
| Fine-tune NLLB-200 on SALT, score on FLORES+ | Done, one run per direction, result is mixed |
| Review desk (Streamlit) and approved-only export | Done |
| Soma learner site (React), 3 modules, 18 lessons, all approved | Built and published |
| Trusted glossary (23 terms) | 7 approved, 16 still draft |
| Base-model comparison, NLLB vs TranslateGemma 4B | NLLB scored; TranslateGemma first run failed, rerun pending |
| Larger human-approved dataset, QLoRA fine-tune, frozen test set, blind human rating, public release | Planned |

---

## How it works

```
English lesson (content/course.csv)
      |
      v
NLLB-200 drafts Luganda            (runs on Kaggle, never on the laptop)
      |
      v
Streamlit review desk              (prototype/review.py: a Luganda speaker edits and approves)
      |
      v
web/public/data/approved.json      (src/export_approved.py: approved rows only)
      |
      v
Soma learner site                  (web/, React + Vite, built to web/dist and served by Cloudflare)
```

Every lesson keeps three separate versions: the machine draft, the reviewer's edit, and the approved text. The approved text is only filled when a reviewer approves, so the history of every edit is kept.

The same data also feeds a first, simpler Streamlit version of the learner app (`prototype/app.py`), kept for local demos.

Content files:

| File | What it holds |
| --- | --- |
| `content/modules.csv` | 3 modules, all approved |
| `content/course.csv` | 18 lessons (6 per module), all approved |
| `content/glossary.csv` | 23 AI terms with Luganda term and explanation: 7 approved, 16 draft |
| `data/glossary/glossary.csv` | Older term list used for rough key-term hints in the review desk |

---

## What we tried and what we found

### 1. Four drafting pipelines

| ID | Pipeline | Steps |
| --- | --- | --- |
| T | Control | NLLB translates. No simplification. |
| A | Direct | Qwen2.5 simplifies and writes Luganda in one step. |
| B | Translate, then simplify | NLLB translates, Qwen simplifies the Luganda. |
| C | Simplify, then translate | Qwen simplifies in English, NLLB translates. |

The pilot used 10 short texts (7 AI topics such as "What is data" and 3 everyday topics such as "Taking a bus"). A Luganda speaker read the outputs. NLLB alone gave good Luganda with a few word mistakes (for example "cat" came out as a different word). Qwen confused Luganda with Swahili, so the decision was **NLLB only**. Saved outputs are in `outputs/pilot_v1/`.

### 2. Fine-tuning NLLB on SALT

NLLB-200 distilled 600M was fine-tuned on English-Luganda pairs from [SALT](https://huggingface.co/datasets/Sunbird/salt) and scored, together with the untouched baseline, on the same 1,012 sentences from [FLORES+](https://huggingface.co/datasets/openlanguagedata/flores_plus) devtest. SALT was used only for training and validation.

| Direction | Metric | Baseline | Fine-tuned | Change |
| --- | --- | --- | --- | --- |
| English to Luganda | BLEU | 7.15 | 6.80 | -0.35 |
| English to Luganda | chrF++ | 34.55 | 35.79 | +1.24 |
| Luganda to English | BLEU | 20.03 | 18.35 | -1.68 |
| Luganda to English | chrF++ | 41.64 | 40.47 | -1.17 |

The result is mixed and inconclusive. It is one run per direction, so a real effect cannot be told apart from chance. The project rule is that base NLLB stays the fallback unless fine-tuning clearly helps, and so far it has not. Tables: `results/tables/flores_baseline.csv` and `flores_finetuned.csv`.

| Setting | Value |
| --- | --- |
| Base model | `facebook/nllb-200-distilled-600M` |
| Data | 23,155 train and 1,218 validation pairs (SALT, after cleaning); 1,012 test sentences (FLORES+ devtest) |
| Optimizer | Adafactor, learning rate 1e-4, warmup 3% |
| Epochs | up to 3, early stopping with patience 2 |
| Batch | 8 per step, 4 accumulation steps (effective 32) |
| Max length | 128 tokens |
| Precision and hardware | fp16, Kaggle T4 |
| Seed | 42 |
| Evaluation decoding | beam search, 4 beams |

Settings live in `config/settings.yaml`. The training code is `src/finetune_nllb.py`, run from `notebooks/03_finetune_nllb_kaggle.ipynb`.

### 3. Choosing a base model

The candidates are compared on 30 selection sentences (`data/model_selection/items.csv`), zero-shot, greedy decoding, with the same metrics. These 30 sentences are never used for training or shown to learners.

| Model | chrF++ | 95% bootstrap interval | Key terms |
| --- | --- | --- | --- |
| NLLB-200 600M | **46.06** | 36.76 to 56.17 | 11 of 34 (0.324) |
| TranslateGemma 4B | 0.00 | 0.00 to 0.00 | 0 of 34 |

The TranslateGemma score is **not a fair result**. That run used fp16, where Gemma 3 models overflow, and it returned 30 empty outputs. A rerun in a safe precision is still to do, and Luganda is not among the languages TranslateGemma was evaluated on. Until that rerun, NLLB is the only model with a usable score.

The reference translations are reviewer-approved Luganda, and each began as an NLLB draft. That favours NLLB, so the scores are a starting point and not a verdict. The 95% interval is wide because there are only 30 sentences. Scores: `results/model_selection/summary.csv`.

### 4. How much do reviewers still fix?

Reviewers changed about two thirds of each machine draft, measured at character level (difflib similarity).

- Average change **66%**. 17 of 18 lessons were edited.
- 15 of 18 lessons were changed by more than 25%.
- Module 3 lessons were changed by 82% to 98%.

This is an **edit rate, not an accuracy score**. It says how much human work was needed, not how correct the final text is. It is the reason the approval step exists.

---

## Metrics

| Metric | What it measures |
| --- | --- |
| BLEU | Strict word and phrase overlap with a reference |
| chrF++ | Character-level overlap; gentler for a language where word endings change a lot |
| Bootstrap 95% interval | 1,000 resamples of the test set (seed 42) to show how much a score could move |
| Key-term accuracy | Hits divided by opportunities over approved glossary terms |
| Number accuracy | Whether source numbers are kept (blank in the selection run, because the 30 sentences contain no numbers) |
| Edit rate | Share of a draft a reviewer changed |

Code: `src/metrics.py`, `src/eval_translation.py`.

---

## Run it

### Setup (laptop, no GPU needed)
```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m pytest -q                # 99 tests
python -m src.validate_data        # checks the data files
```

### Review desk and the Streamlit learner app
```bash
streamlit run prototype/review.py   # edit a draft, then approve it
streamlit run prototype/app.py      # Streamlit version of Soma (approved text only)
```
On Windows use backslashes (`prototype\review.py`). Open the link it prints (usually http://localhost:8501). Approving a lesson or term saves it and then refreshes the export. If the export fails, run it yourself:
```bash
python -m src.export_approved       # writes web/public/data/approved.json
```

### The Soma site (React)
```bash
cd web
npm install
npm run dev        # local preview
npm test           # web tests
npm run build      # builds web/dist
```
`wrangler.jsonc` points Cloudflare at `web/dist`. Because `web/dist` is not in git, Cloudflare must run `npm install` and `npm run build`.

### Anything that loads a model (Kaggle or Colab)
Models need a GPU, so they run in notebooks:

| Notebook | Purpose |
| --- | --- |
| `01_pilot_colab.ipynb` | The four-pipeline pilot |
| `02_finetune_and_phase2_colab.ipynb` | Fine-tuning and second-phase runs |
| `03_finetune_nllb_kaggle.ipynb` | NLLB fine-tune on SALT and FLORES+ scoring |
| `03_model_selection_kaggle.ipynb` | NLLB and TranslateGemma on the 30 selection sentences |

GPU packages are in `requirements-gpu.txt`; the fine-tune notebook also uses `datasets`, which is not listed there. Gated models (Gemma) need a Hugging Face token with the licence accepted, saved as a Kaggle Secret named `HF_TOKEN`. Scoring the saved model outputs runs on the laptop:
```bash
python -m src.metrics --files outputs/model_selection/nllb.csv outputs/model_selection/translategemma-4b.csv
```

---

## Repository map

```
config/      settings.yaml (all settings), prompts.yaml; gate.yaml and gate_criteria.md are from the earlier plan and are not used
content/     modules.csv, course.csv, glossary.csv (the trusted learner content)
data/        pilot_texts, test_texts, model_selection, glossary (older), parallel (public data, not in git)
devpost/     approved scope, product spec, checklist, visual style
notebooks/   Kaggle and Colab notebooks
outputs/     pilot_v1/ and model_selection/ (one CSV per pipeline or model)
prototype/   review.py (review desk), app.py (Streamlit learner app), ui.py (look and feel)
ratings/     rating guide for the planned human study
results/     tables/ (FLORES+ scores), model_selection/summary.csv
src/         code (see below)
tests/       pytest, runs without a GPU
web/         the React + Vite learner site and its approved.json export
STATUS.md    dated progress notes and open work
AGENTS.md    project rules and decisions
```

| Script | What it does | Used for reported results |
| --- | --- | --- |
| `pipelines.py`, `run_pipelines.py`, `models.py` | The four pipelines and the model loaders; NLLB uses 4-beam search, Qwen is greedy | Yes (pilot) |
| `prepare_parallel.py`, `overlap_check.py` | Clean and split SALT, remove overlap with test data | Yes (fine-tune data) |
| `finetune_nllb.py` | Fine-tunes NLLB | Yes |
| `eval_translation.py` | BLEU and chrF++ on FLORES+, both directions | Yes |
| `model_selection.py`, `metrics.py` | Run and score the base-model comparison | Yes |
| `course_store.py`, `review_actions.py`, `export_approved.py`, `translate_course.py` | Store lessons, save reviews, approved-only export, fill empty NLLB drafts | Yes (the app) |
| `progress.py`, `prepare_visuals.py` | Learner progress on a device; app images | App only |
| `validate_data.py`, `common.py`, `error_tagging.py` | Data checks, shared helpers, rough hints for the review desk | Support |
| `make_blind_sets.py`, `analysis.py`, `migrate_pilot.py` | Blind rating sheets, rating analysis, one-time pilot split | Built for the planned human study |
| `backtranslate.py`, `warnings_check.py`, `build_prototype_content.py` | Warning flags and an old table builder | Built, not part of the results |
| `finetune_qwen.py` | QLoRA for Qwen | Built, not used (Qwen was dropped) |

---

## Known limitations

- The finished experiment covers translation adaptation, not a finished simplification model.
- Fine-tuning results are from a single run per direction.
- The model-selection sample is 30 sentences and human review covers 18 lessons.
- The TranslateGemma result is from a failed precision setting and should not be read as its real score.
- The key-term metric uses exact string matching, so it misses Luganda word changes, and for some terms it accepts the English form, which can credit a model for leaving a term in English.
- BLEU, chrF++ and edit rate do not measure simplicity, factual accuracy or learner comprehension. No learner study has been run yet.
- Only 7 of 23 glossary terms are approved.
- Compute is limited to the free Kaggle GPU, and public Luganda data is small. No Luganda simplification dataset was found in the literature review.

---

## Roadmap

1. **Choose the base model.** Rerun TranslateGemma in a safe precision and compare it with NLLB.
2. **Build the data.** More lessons and open translation data, plus a human-approved glossary of terms with Luganda explanations, made with a small team of Luganda-speaking reviewers.
3. **Fine-tune.** QLoRA in two stages (translation fluency, then explanation pairs), several seeds, compared with the zero-shot baseline.
4. **Evaluate.** A frozen test set kept apart from all training and selection, automatic metrics first, then blind human rating with agreement measured by kappa. Test with real learners, with consent.
5. **Release.** A model, a human-approved dataset and an evaluation toolkit, once source licences are checked.

---

## Data and licences

| Source | Use | Licence |
| --- | --- | --- |
| [SALT](https://huggingface.co/datasets/Sunbird/salt) (Sunbird AI) | Training and validation | CC BY-SA 4.0 |
| [FLORES+](https://huggingface.co/datasets/openlanguagedata/flores_plus) | Test set | CC BY-SA 4.0 |
| NLLB-200 (Meta) | Drafting model | CC BY-NC 4.0 (non-commercial) |
| Qwen2.5 3B (Alibaba) | Pilot only | See its model card |
| TranslateGemma 4B (Google) | Under comparison | Gemma terms of use, accepted on Hugging Face |

Raw and prepared public parallel data, model files, keys and local progress files are kept out of git (see `.gitignore`). The lessons, glossary, selection sentences and approved Luganda are original project work. Any dataset or model released from this project will state its licence, which depends on the licences above. The repository itself has no `LICENSE` file yet.

---

## References

Selected papers behind the design: Kimera et al. 2023 (Luganda-English corpus), Akera et al. 2022 (machine translation in Uganda), Mallinson et al. 2020 and Ryan et al. 2023 (cross-lingual and multilingual simplification), Agrawal and Carpuat 2024 and Devaraj et al. 2022 (meaning and factuality in simplification), Mehta et al. 2020 (simplify-then-translate), NLLB Team 2024, Qwen Team 2024. Full IEEE references are on the project poster.
