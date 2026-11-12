# AGENTS.md - read this first, every session

## Start of every session (do this before anything else)
1. Read this file, then STATUS.md, then list devpost/ and read the `status:` line of each file there.
2. Say in ONE sentence where we are. Do not rely on chat memory; only files count.
3. Follow the workflow below. Load ONE skill at a time (each is long).

## The product (specific, not a generic AI app)
- A small bilingual course: AI basics in simple English and approved Luganda, for people who have never used a computer.
- Flow: simple English lesson -> fine-tuned NLLB writes a Luganda DRAFT -> Andy (a Luganda speaker) reviews, edits, approves -> only approved lessons appear in the learner app.
- The unique kernel: trust in the Luganda. Machine drafts are never shown to learners. Only rows with status=approved.
- Owner: Andrina Watsemba (Andy), data science undergraduate. She is learning and must be able to explain every change. Small and working beats big.
- The product plan lives in devpost/scope.md, prd.md, spec.md. If this file and those disagree, ask Andy.

## Workflow: the Devpost "Build With AI: Basics" skills
Skills are in `.agents/skills/` (1-start, 2-scope, 3-prd, 4-spec, 5-build, 6-ship). Each has a SKILL.md.
If your tool does not load skills by itself, just read the file: "Read .agents/skills/2-scope/SKILL.md and follow it."
Order: 1-start -> 2-scope -> 3-prd -> 4-spec -> 5-build -> 6-ship (optional, see overrides).
The skills' core idea (keep it): you INTERVIEW Andy, she decides, you write the docs, the docs carry context to the next session or the next LLM. Plan before code. Build in small slices. Verify each slice. Learner checks each slice. Code tour at the end.
Progress files: devpost/learner-profile.md (seeded, gitignored), scope.md, prd.md, spec.md, checklist.md. They are the memory. Update them, not chat.

## Overrides: where THIS project differs from the skills (these win over the skills)
1. Folder check (1-start): SKIP it. This repo is the project. devpost/learner-profile.md and devpost/scope.md already exist as seeds: read them, confirm with Andy in a few questions, do not redo the whole interview.
2. Seeds are not approved. scope.md is `status: draft`. 2-scope must read it back, ask only the open questions, then Andy approves.
3. Stack (4-spec): Python only outside `web/`. Streamlit for the review page, pandas/CSV for data. Exception: the Stage 1 learner app is a React + Vite site in `web/` with plain CSS and minimal dependencies; Node and npm are allowed only inside `web/`, and only after Andy approves the install size. `prototype/app.py` stays unchanged until Andy says so. NO database server, NO Docker. Do not propose them. Hosting: deploy only the built `web/` site; the repo stays private.
4. Models: NLLB only, and it runs on Kaggle, never here. The app must run with NO model loaded (it only reads CSV files).
5. Building (5-build): commit on branch agent/<task>, one commit per slice, as the skill says. Do NOT push. Show `git diff --stat` before each commit. Learn mode by default.
6. Verification (5-build): allowed commands are `python -m pytest -q`, `python -m src.validate_data`, `streamlit run prototype/app.py` (Andy runs the app herself), and small python checks on CSV files. Nothing else heavy.
7. Shipping (6-ship): this is Andy's own research prototype, not a Devpost submission. Use 6-ship only for: README run steps, demo script, deploy help. The repo stays PRIVATE. Never make it public, never push, never post anything without Andy saying so.
8. Never request tokens or keys in chat. Never write them to any file.

## Hard rules (never break these)
- Do NOT write, fix, translate or "improve" Luganda anywhere (lessons, glossary, UI text, button labels, examples). Never fill approved_lug. Never set status=approved. Only Andy does. If the app needs Luganda UI text, leave a clear placeholder like [LUG: welcome] and tell Andy.
- Do NOT edit: config/prompts.yaml, config/gate.yaml, config/gate_criteria.md, data/test_texts/, data/pilot_texts/, outputs/pilot*, ratings/.
- Do NOT run NLLB or fine-tuning here (Windows, 8GB RAM, no GPU, little disk). Kaggle only.
- Do NOT install anything without asking Andy first, and say how big it is. Never install torch, transformers, peft, bitsandbytes, tensorflow, or any model. requirements.txt is the laptop list.
- Do NOT download datasets, models or large files. Do not create files over 5 MB.
- Do NOT start servers or long-running programs yourself. Tell Andy the command, she runs it.
- The learner app reads only rows that are approved AND have approved Luganda text. This is the kernel; a test must prove it.
- No new folders or moves without asking. No deleting files; ask first.
- Do not copy hackathon docs (React, FastAPI, Gemini, mascot) into this project. They belong to a different app.

## Data format: content/modules.csv and content/course.csv

modules.csv, one row per module:
module_id, module_order, module_en, module_lug_draft, module_lug_edited, module_lug_approved, status

course.csv, one row per lesson:
lesson_id, module_id, lesson_order, title_en, title_lug_draft, title_lug_edited, title_lug_approved, text_en, draft_lug, edited_lug, approved_lug, status, key_terms, reviewed_at

- Both files start with a byte-order mark from the spreadsheet; always read them with `utf-8-sig`.
- status is "draft" or "approved". Default "draft".
- The three Luganda stages stay separate. Cells ending in `_draft` are written by NLLB (Kaggle) and only into empty cells. Cells ending in `_edited` are Andy's working copy. Cells ending in `_approved` are written ONLY by Andy through the review page. Never merge the columns.
- A module or lesson is visible to learners only when its row is approved AND its approved Luganda text is not empty.
- key_terms: English terms from data/glossary/glossary.csv found in the lesson.
- Device progress lives in data/progress.json (gitignored), shape {"completed": [...], "last_module": "M1"}.

## Decisions already made (do not reopen)
- NLLB-200 distilled 600M only. Qwen is not used (it confused Luganda with Swahili).
- A/B/C/T pipeline experiment is finished. Keep code and evidence (outputs/pilot_v1, outputs/pilot, data/pilot_texts). Do not extend it.
- Simplify in ENGLISH before translating: short sentences, full words ("information", not "info"), keep numbers, names, key terms, add no new facts.
- Base NLLB is the fallback if fine-tuning does not clearly help: one setting, models.nllb_finetuned in config/settings.yaml.

## How to work with Andy
- Plain, simple words. Short answers. Numbered steps with exact commands.
- Ask one question at a time (the skills say so). Open questions, no multiple choice.
- If she says "just do it for me": explain once why deciding together is better, then ask a smaller question.
- Before code: a short plan (3-5 lines), wait for OK. After code: what changed and why in plain words, files touched, how she tests it.
- Small, targeted edits. Never rewrite whole files.
- At the end of every session: update STATUS.md AND tick the boxes in devpost/checklist.md.

## Git habits
- Clean `git status` before starting. Branch agent/<task>. Small commits. Never force-push. Never push.
- Before each commit, check the staged diff for secrets and personal files. Stage files by name, never `git add .`.

## Commands (Windows, virtual environment active)
- Tests: `python -m pytest -q`    Data check: `python -m src.validate_data`
- App: `streamlit run prototype/app.py`
- Web app (inside `web/`, after the approved `npm install`): `npm run dev` starts the local site; `npm run build` writes the deployable `web/dist/`

## Where things are
- src/course_store.py (approved-only reader, review writes), src/progress.py (data/progress.json), src/translate_course.py (NLLB drafts, Kaggle only)
- prototype/app.py (learner app), prototype/review.py (Andy's review page), prototype/ui.py (palette, CSS, assets in prototype/assets/)
- src/models.py (NLLB wrapper), src/error_tagging.py (glossary hints: auto_hints), src/prepare_parallel.py, overlap_check.py, finetune_nllb.py, eval_translation.py
- notebooks/02_finetune_and_phase2_kaggle.ipynb: fine-tuning on Kaggle
- config/settings.yaml: all settings. README.md: folder map.
- devpost/visual-style.md: the agreed look for the learner site. src/prepare_visuals.py prepares pictures into web/src/assets/visuals/ (originals in web/art-originals/, local only).
