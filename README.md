# Cross-Lingual Simplification (English to Luganda)

Compares four ways of turning English text into simple Luganda, and tests whether fine-tuning helps.
Models: NLLB-200 (distilled 600M) for translation, Qwen2.5 for simplification.

| ID | Pipeline | Steps |
|---|---|---|
| T | Control | NLLB translates. No simplification. |
| A | Direct | Qwen simplifies and writes Luganda in one step. |
| B | Translate, then simplify | NLLB translates, Qwen simplifies the Luganda. |
| C | Simplify, then translate | Qwen simplifies in English, NLLB translates. |

Phase 2 reruns them with a fine-tuned model: **T+, B+, C+** (fine-tuned NLLB) and **A+** (QLoRA Qwen, only if the gate says so).

## Where things run
- **Laptop (no GPU):** writing the data, validation, blind sheets, error tagging, analysis, prototype, tests.
- **Kaggle (free GPU, recommended) or Google Colab:** anything that loads NLLB or Qwen: pipelines, back-translation, FLORES scores, fine-tuning. Notebooks are in `notebooks/` (`*_kaggle.ipynb` and `*_colab.ipynb`).

## Setup
```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pytest -q                                              # should pass
```

## Workflow (in order)
1. **Write the data** (by you): `data/test_texts/texts.csv` (40 `ai` + 20 `everyday`, 10 rows with `pilot=1`), `data/glossary/glossary.csv` (20-30 terms; several accepted Luganda forms separated by `;`). Check: `python -m src.validate_data`
2. **Fix the gate numbers**: fill `config/gate.yaml` + `config/gate_criteria.md`, **commit before any run**.
3. **Pilot** (Kaggle): `notebooks/01_pilot_kaggle.ipynb`. Read the outputs. Set the warning thresholds in `config/settings.yaml` and commit.
4. **Phase 1 full run** (Kaggle): `python -m src.run_pipelines --phase 1` then `src.backtranslate` and `src.warnings_check`.
5. **Rating sheets**: `python -m src.make_blind_sets --name phase1 --files outputs/phase1/A.csv outputs/phase1/B.csv outputs/phase1/C.csv`. Send readers the sheets in `ratings/blind_sets/phase1/` (with `ratings/rating_guide.md`). **Never send `ratings/answer_key/`.** Save their returned files as `ratings/completed/phase1_reader1.xlsx`, `phase1_reader2.xlsx`.
6. **Error tagging**: `python -m src.error_tagging --name phase1 --files outputs/phase1/*.csv`, then fill the count columns in `ratings/error_tagging/phase1_tagging.xlsx`.
7. **Analyse + gate**: `python -m src.analysis --sets phase1 --gate`. Tables go to `results/tables/`.
8. **Phase 2A**: `prepare_parallel`, `eval_translation --label baseline`, `finetune_nllb`, `eval_translation --label finetuned --finetuned` (see notebook 02).
9. **Phase 2 pipelines + rating**: `run_pipelines --phase 2`, then `make_blind_sets --name phase2 --reuse-texts-from phase1 --files outputs/phase2/B+.csv outputs/phase2/C+.csv outputs/phase1/B.csv outputs/phase1/C.csv` (use the same readers).
10. **Phase 2B** only if the gate says so: `overlap_check` on the pairs, `finetune_qwen`, `run_pipelines --phase 2 --pipelines A`.
11. **Prototype**: `python -m src.build_prototype_content --output-file outputs/phase1/B.csv`, a Luganda speaker marks rows `yes`, then `streamlit run prototype/app.py`.

## Folder map
```
config/      settings.yaml (all settings) · prompts.yaml (the one set of simplification rules)
             gate.yaml + gate_criteria.md (decision gate, fixed BEFORE running)
data/        test_texts · glossary · simplification_pairs · parallel (public data) · flores
src/         the code (see below)
outputs/     pilot/ phase1/ phase2/ : one CSV per pipeline (text_id, pipeline, phase, source, intermediate, output)
ratings/     rating_guide.md · blind_sets/ · answer_key/ (private) · completed/ · error_tagging/
results/     tables/ and figures/ made by the scripts
notebooks/   Kaggle and Colab notebooks
prototype/   Streamlit app (reads saved results)
tests/       pytest, runs without a GPU
```

## Scripts
| Script | What it does |
|---|---|
| `pipelines.py` | The four pipelines. The order of steps is the experiment. |
| `models.py` | Loads NLLB and Qwen (greedy decoding, so runs repeat). |
| `run_pipelines.py` | Runs pipelines on the texts. Saves after every text and resumes after a crash. |
| `backtranslate.py` / `warnings_check.py` | Warning flags: length, repeated words, missing numbers, back-translation drift. Flags only, never scores. |
| `make_blind_sets.py` | Shuffled reader sheets with 1-5 validation, separate answer key, practice sheet. |
| `error_tagging.py` | Tagging sheet with hints for missing glossary terms, names, numbers. |
| `analysis.py` | Mean ratings, reader agreement, errors by step, Phase 1 vs 2, decision gate. |
| `prepare_parallel.py` / `overlap_check.py` | Clean and split public data, remove anything that overlaps the test data. |
| `eval_translation.py` | BLEU and chrF++ on FLORES-200, both directions. |
| `finetune_nllb.py` / `finetune_qwen.py` | Phase 2A and 2B. |
| `build_prototype_content.py` | Makes the table the prototype reads. |

## Things to know
- **Not tested here:** the GPU code (`models.py`, `finetune_*.py`, `eval_translation.py`, `backtranslate.py`) was written and syntax-checked but never run on real models. Expect small fixes on first run on Kaggle/Colab. Everything else is covered by `pytest`.
- **The prompt rules in `config/prompts.yaml` and the scales in `ratings/rating_guide.md` are drafts.** Edit them to match your report, then freeze them after the pilot.
- **Error-tagging hints are rough.** Luganda words change shape, and names at the start of a sentence are not detected. A person decides every count.
- **Check which conditions get rated in Phase 1** (`rating.conditions_phase1` in settings; default A, B, C) against your report.
- **Licences:** check the Kimera and SALT licences before using them, and keep their raw files out of git (already in `.gitignore`).
- **Do not let AI write the Luganda glossary or the simplification pairs.** That is what the study measures. A Luganda speaker writes or corrects them.
