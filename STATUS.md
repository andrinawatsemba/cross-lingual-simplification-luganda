# STATUS (update at the end of every session)

Last updated: 2026-11-22. Andy: tick or edit the "Check" boxes yourself. They are unconfirmed.

## Done
- Repo on GitHub (private): scripts, config, Kaggle notebooks, tests (48 passing).
- Kaggle works (GPU T4 x2, Internet on).
- Pilot run twice on 10 pilot texts. Evidence kept in outputs/pilot_v1 and outputs/pilot.
- Agent setup v2: AGENTS.md + Devpost skills in .agents/skills + seeded devpost/ docs.
- 2-scope approved (2026-11-10): app named Soma; devpost/scope.md is `status: approved`.
- 3-prd approved (2026-11-10): devpost/prd.md is `status: approved`; scope aligned to one-language-at-a-time.
- 4-spec approved (2026-11-10): devpost/spec.md is `status: approved`; two CSVs (content/modules.csv, content/course.csv), approved-only loader, Finish lesson button.
- 5-build in fast mode, all 6 slices committed (2026-11-10, now on `main`) and pushed (2026-11-11):
  1. approved-only content store + hidden-draft test
  2. review page, save working copy, approve
  3. review safety rails (key terms, Reset, Unpublish, edited since, empty draft)
  4. NLLB draft translator (`--model base|finetuned`, fake-translator tests)
  5. Soma screens, modules, lesson list, assets
  6. lesson reading, Finish lesson, resume, Start fresh
- Reopened and re-approved 2-scope, 3-prd and 4-spec on 2026-11-11 for Stage 1: learner app becomes React + Vite in `web/` reading an exported `approved.json`; Streamlit stays for the review page; old Streamlit learner app unchanged. All three are `status: approved`.
- Content files are Andy's: content/modules.csv (3 modules) and content/course.csv (18 lessons), all approved by Andy; NLLB drafts and her edited copies are filled.
- Stage 1 slice 3 committed on `agent/react-plan` (`8420dfc`, `57d29db`, `3108975`); not pushed.
- Visual polish (2026-11-12, between slices 3 and 4): `devpost/visual-style.md` added and linked from AGENTS.md; `src/prepare_visuals.py` prepares the pictures from `web/art-originals/` (gitignored) into `web/src/assets/visuals/`; `visuals.js` + `Art` fallback; navy top bar and welcome hero, course-home hero card, module cards with cover, facts (`6 · ~10 min`) and a thin progress bar, Continue card, not-available art in the empty state, grain overlay with an off switch, and celebration CSS ready for slice 4. New progress helpers and reading-time estimate (60 words per minute) live in `contentApi.js`; 18 web tests pass; `npm run build` passes.
- Build sizes (dist): pictures 733 KB in total; welcome is the heaviest screen at about 553 KB raw (logo 192 KB + hero 122 KB + JS 232 KB + CSS 7 KB), about 395 KB with JS/CSS gzipped. Logo is the 256-colour PNG (192 KB); the true-colour 448 KB copy is in `web/art-originals/compare/` for comparison only.
- Stage 1 slice 4 (2026-11-12): lesson reading with one language at a time, `Maliriza essomo` with the CSS celebration, ticks and `1 / 6` progress on the lesson list, Start fresh at the bottom of that list behind the existing confirmation, the language choice now survives a reload (`soma.language`), and opening the site with no hash goes to the last lesson list. Verified in the browser: welcome → home → modules → lesson → switch language (scroll stays) → Finish (✓, then list with tick) → reopen at no hash resumes → Start fresh clears progress and returns to welcome. Console clean; 20 web tests, 60 Python tests and `npm run build` pass.
- `module-1-cover` is 1008x1061, so it is centre-cropped to 1008x1008 (13 px off the top and 13 px off the bottom) and resized to 800x800; module 2 and 3 are already square. Previews: `web/art-originals/crop-previews/`.
- Stage 1 slice 5 (2026-11-13): every screen has its hash link, a direct link opens the right screen and seeds its parent so Back stays in the app, and a missing or unapproved link shows the not-available screen with Andy's sentence `[Lino Essomo Teliliwo: This lesson is not available.]`, `Emabega` and a course button. `resolveRoute` uses `sameId`, so ids match whatever the case; nothing resolves to a draft. Browser-verified: `#/lesson/m1l2` after a real load, language switch, Back, `#/lesson/NOPE`, `#/module/NOPE`, `#/nope`, Back from an unresolved link; console clean. 24 web tests and `npm run build` pass.
- Stage 1 final review (2026-11-13): Andy walked the whole site at phone and desktop width and said it "looks good and clean". No changes requested. 24 web tests, 60 Python tests, `npm run build` and the approved-only export (3 modules, 18 lessons, all with approved Luganda) pass. `python -m src.validate_data` still flags empty `data/test_texts/texts.csv`; that is the Kaggle evaluation set, not the learner site.
- Hosting config (2026-11-15): `wrangler.jsonc` at the repo root (`name: soma`, `compatibility_date: 2026-11-01`, static `assets` from `./web/dist`, no server code, no SPA fallback because the site uses a hash router). `npm run build` confirmed `web/dist/index.html` exists. `agent/react-plan` was merged fast-forward into `main` and `main` was pushed to `7b61f30` with Andy's OK. `web/dist/` is gitignored, so Cloudflare must run the build itself (install and `npm run build` inside `web/`) rather than serve committed output.
- Stage 1 slice 6, glossary / key terms (2026-11-15, branch `agent/glossary`, not pushed): `content/glossary.csv` (23 terms, Andy's English explanations imported by exact `term_en` from `content/glossary_explain_en_draft.csv`, which stays untracked and undeleted), store functions with the same three-stage pattern and approve guards, per-version `keyTerms` in the export (English for all terms; Luganda only when the row is approved and both Luganda fields are non-empty, for every `handling`), the review page's Glossary view, `explain_lug_draft` drafting on Kaggle, and the lesson Key words panel. Commits: `01ec470` (CSV), `fd2ceb2` (store), `1767965` (export + re-exported `approved.json`), `7253261` (review view), `e6b4580` (translator), `da231ac` (panel). 83 Python tests, 31 web tests, `npm run build` and the Streamlit AppTest of both review views pass. `data/glossary/glossary.csv` is unchanged and still feeds the old review hint strip; `content/glossary.csv` is the trusted glossary.
- Glossary review and Continue label (2026-11-15, `main`, not pushed): Andy approved 7 glossary terms (artificial intelligence, AI, human intelligence, data, algorithm, machine learning, generative AI); the other 16 rows stay drafts and none is edited-but-unapproved. `approved.json` re-exported and matches a fresh export: 18 lessons, 89 English key-term entries, 38 Luganda ones, and every lesson now shows Luganda key words. `CONTINUE_LUG` holds Andy's label `Tandikira we wakoma`. The committed-glossary test now checks the trust rules (approved rows complete, drafts without approved Luganda) instead of the empty seed, and the Continue test asserts her exact label. Kaggle's `8eae8b5` (NLLB `explain_lug_draft`) was already an ancestor of `main`; the pull was clean. Commits: `0beb6e0`, `fdda596`, `2e8c8fc`. 83 Python tests, 31 web tests and `npm run build` pass.
- Key words label (2026-11-15, `main`, pushed with the rest): `KEY_WORDS_LUG` holds Andy's heading `Ebigambo eby'omugaso`, so no `[LUG:` placeholder is left in the interface. The placeholder test now asserts her exact label, the scan allows no placeholder outside `copy.js`, and the panel test escapes HTML entities so her apostrophe matches what React renders. Commit: `f67fd1f`. 83 Python tests, 31 web tests and `npm run build` pass.
- Model selection (2026-11-22, branch `agent/model-selection`, not pushed): compares base NLLB-200 600M with TranslateGemma 4B zero-shot on 30 selection-only items. `data/model_selection/` has the items, their sources and a README saying they are never training data and stay apart from the 60-text test set. New `src/model_selection.py` (greedy decoding, saves after every item, resumes after a crash, writes a `.meta.json` with model id, revision and library versions), `src/metrics.py` (chrF++ with a bootstrap 95% CI, key-term accuracy from the 7 approved glossary terms, number accuracy; writes `results/model_selection/summary.csv`), `tests/test_metrics.py` (11 tests) and `notebooks/03_model_selection_kaggle.ipynb` (2xT4, `HF_TOKEN` from Kaggle Secrets, never printed). 94 Python tests pass. The GPU code is untested until the notebook runs; Luganda code `lg` is not listed on the TranslateGemma card. Commits: `8e99177`, `9348527`, `203d32c`.
- Model selection first run and fixes (2026-11-22, `agent/model-selection`, pushed): Kaggle ran the notebook. NLLB scored chrF++ 46.06 (95% CI 36.76-56.17), key terms 11/34, no numbers in the items. TranslateGemma 4B in fp16 produced an EMPTY output for all 30 items (chrF++ 0.00). Two bugs fixed: the meta sidecar crashed on a missing output folder (folders are now created before every write, in the runner and in metrics), and the resume logic treated empty outputs as finished (empty rows are now retried, and a warning prints when more than 10% of outputs are empty). TranslateGemma now defaults to 4-bit (nf4, fp16 compute); plain fp16 is a documented Gemma 3 failure mode (empty/`<pad>` outputs). New `--debug` mode prints, for one item, the full rendered prompt, the input token count, the raw generated token ids and the decoded text with and without special tokens; the notebook has debug cells for lg in 4-bit, lg in fp16 and English-to-Spanish in fp16. 99 Python tests pass. Still unverified without a GPU: whether 4-bit fixes the empty output, whether `lg` is accepted, and bf16 on a T4.

## Pilot findings (Andy's own reading as a Luganda speaker)
- NLLB alone: good Luganda, a few word mistakes ("cat" came out as a different word).
- Qwen confuses Luganda with Swahili. Decision: NLLB only.

## Where we are in the workflow
- [x] Re-approve scope, PRD and spec after the React Stage 1 change (2026-11-11)
- [x] 1-start (profile confirmed)
- [x] 2-scope approved
- [x] 3-prd approved
- [x] 4-spec approved
- [x] 5-build Stage 0 checklist approved, all 6 slices ticked
- [x] 5-build Stage 1 slices 1–5 (export, publish loop, first screens, lesson reading and progress, links and not-available)
- [x] Stage 1 slice 6: glossary / key terms (2026-11-15, `agent/glossary`, not pushed)
- [x] Final review (2026-11-13): whole site walked, no changes requested. Pushed `agent/react-plan` to GitHub (`2c78349`).
- [x] Code tour and app map: guided tour given and `devpost/app-map.html` committed (`7b61f30`); optional practice offered, not yet taken.
- [x] Cloudflare static config at the root, `main` merged and pushed (`7b61f30`, 2026-11-15).
- [ ] Optional 6-ship: README run steps, demo script, and the actual Cloudflare deploy run (repo stays private).

## Open for Andy (learner checks, not done yet)
- [x] Visual polish look: checked 2026-11-13; Andy: "it all looks good and clean".
- [ ] Logo: compare `web/art-originals/compare/logo-512-truecolor.png` with the 256-colour `web/src/assets/visuals/logo.png`; tell me if the gradients look banded.
- [ ] Module 1 crop: check `web/art-originals/crop-previews/module-1-cover-preview.png`.
- [ ] Gold and teal: `#E2C485` and `#3FBFAF` are sampled from the art. Send the exact values when you have them.
- [x] Slice 5 look: checked 2026-11-13, "all is well".
- [x] Journey: checked 2026-11-13 during the final walk (lesson, language switch, Finish, tick, reopen, Start fresh).
- [ ] Kaggle: paste the draft cell from spec.md (`python -m src.translate_course --model base`), then review real drafts in prototype/review.py
- [ ] Key words (slice 6): check the panel on a lesson in English, then switch to Luganda and confirm the 7 approved terms show with your words; try one more term in the Glossary view (Save, Approve, Unpublish).
- [ ] **Luganda work still to do:**
  - The remaining 16 glossary terms and their explanations: `content/glossary.csv` is ready, and the review page's Glossary view is where you fill them.
  (All interface labels are now supplied, so no `[LUG:` placeholder remains. 2026-11-11: Emabega, Maliriza essomo, Tandika obuggya, Sazaamu, Yee, tandika buggya, Amasomo gategekebwa, Kino kijja okusiimuula by’otuseeko ku kyuma kino. 2026-11-12: `[Lino Essomo Teliliwo: This lesson is not available.]` for the not-available screen. 2026-11-15: `Tandikira we wakoma` for the Continue card and `Ebigambo eby'omugaso` for the key words panel.)

## Parallel track (Andy, not the agent)
- [ ] Pilot/test split applied and pushed
- [ ] Kimera and SALT downloaded, licences read, saved as CSV with columns en,lug
- [x] content/course.csv: 18 English lessons in 3 modules written and pushed (2026-11-10)
- [x] Generate Luganda drafts on Kaggle (draft_lug filled)
- [ ] Fine-tune NLLB on Kaggle, compare with base (FLORES + Andy reads pilot sentences)
- [x] Andy reviews and approves lessons (18 of 18 approved)

## Plan (a few days)
- Day 1: agent planning (2-scope, 3-prd, 4-spec, about 1 to 1.5 hours). Andy writes lessons. Start Kaggle data upload.
- Day 2: 5-build slices: course.csv loader + approved-only learner app; review page. Fine-tune on Kaggle in the background.
- Day 3: base vs fine-tuned, pick one, draft all lessons on Kaggle, import drafts.
- Day 4: Andy reviews and approves. Final review, code tour, deploy, demo.

## Risks
- Fine-tuning may not beat base NLLB. Fallback: base + human approval.
- Word mistakes slip through. Review step and glossary hints are the safety net.
- Free agent quota may run out mid-session. The devpost/ files and this file let any other LLM resume.

## Open questions
- Other Luganda reviewers?
- Demo host: Streamlit Community Cloud or Hugging Face Spaces (private repo allowed?)
- App name.
