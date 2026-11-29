---
doc: checklist
status: approved
---

# Build Checklist

Build mode: fast

Stage 0 (the Streamlit learner app, six slices) is complete; its checklist stays in git history.

## Slices

- [x] **1. The export proves the kernel**
  Becomes usable: `python -m src.export_approved` writes `web/public/data/approved.json` with approved versions only, and a test proves no draft, working copy, status or review date can reach it — including when nothing is approved.
  Why now: This is the kernel's enforcement point and every screen reads that file. Andy asked for this slice before any screens, and the test is the evidence the rule holds.
  PRD ref: `prd.md > Product Decisions` (Stage 1 platform decisions); `prd.md > What We're Building`
  Spec ref: `spec.md > Components` (Export, Shared content store); `spec.md > Data Model` (`approved.json`, Visibility rules); `spec.md > File Structure`
  Build: Add `src/export_approved.py` with `export_approved(output_path=..., content_dir=...)`: read both CSVs through `src/course_store.py`, keep approved modules and lessons with approved Luganda, write English and Luganda versions each marked `stage: "approved"`, split `key_terms` on `;`, fall back to the English title when the approved Luganda title is empty, refuse any value containing `[LUG:`, write atomically, and return the live lesson count. Add a CLI that prints the count. Add `tests/test_export_approved.py` for approved-only fields, zero approved, the multilingual shape, the placeholder guard, the old file surviving a failed export, the default path, and the committed `web/public/data/approved.json` (read-only key allow-list, every stage approved, and equal to a fresh export from `content/`). Generate and commit `web/public/data/approved.json` from Andy's approved content.
  Verify (mechanical): `python -m pytest -q` passes; `python -m src.export_approved` reports 18 lessons live; a small python check prints the top-level keys and the module and lesson counts, and searches the file for `status`, `reviewed_at`, `draft_lug` and `edited_lug`.
  Learner check: Open `web/public/data/approved.json` and confirm it lists 3 modules and 18 lessons, every version says `approved`, and no draft text appears. Tell me if anything looks out of place.
  Commit: `Add approved-only export and safety tests`

- [x] **2. Approve and Unpublish update the site data**
  Becomes usable: Clicking Approve or Unpublish on the review page rewrites the site data straight away and shows `Site data updated: N lessons live.` Save edits stays silent, a failed export keeps the approval and warns with the manual command, and `python -m src.export_approved` still works alone.
  Why now: This closes the publish loop before any screen exists, so the site always reads a file the review page can actually update; the failure path is tested while the code is small.
  PRD ref: `prd.md > The Core Journey` (Andy's path 3–7); `prd.md > Features and Behavior > Review page` (Approving and unpublishing)
  Spec ref: `spec.md > Components` (Publish actions, Review page); `spec.md > Important Failure Modes`
  Build: Add `src/review_actions.py` with `approve_and_export(lesson_id)` and `unpublish_and_export(lesson_id)` returning `{ok, lessons, error}`; call `src/course_store.py` then `src/export_approved.py`. Wire both buttons in `prototype/review.py` to the actions, show the live-count message on success and the warning plus `python -m src.export_approved` on failure, and leave Save edits on the existing path with no export. Add `tests/test_review_actions.py` for approve, unpublish, save-edits silence, and export failure keeping the decision.
  Verify (mechanical): `python -m pytest -q` passes; a python check on temporary CSVs shows the live count falling after unpublish and rising after approve; the manual export still writes the same file.
  Learner check: On the review page, click Approve on a lesson whose working copy already matches the approved text and confirm the live-count message. Click Save edits on another lesson and confirm no site message appears.
  Commit: `Publish to the site data on approve and unpublish`

- [x] **3. The site opens in Soma's look**
  Becomes usable: `npm run dev` shows the welcome screen (SOMA, logo, `yiga mululimi lwo`, teacher graphic, `tugende tusome`), the course home (`knowledge is power`, `Okumanya Manyi`, `emisomo`, AI-brain visual, the course button) and the three modules in order, all read from the real `approved.json` through `contentApi`. The empty state shows `Amasomo gategekebwa`.
  Why now: This is the first visible end-to-end slice and the earliest point where Andy's look-and-feel feedback can shape the rest of the site.
  PRD ref: `prd.md > Screens and Layout` (Welcome, Course home, Modules); `prd.md > Look and Feel`; `prd.md > Features and Behavior > Learner app` (Empty states)
  Spec ref: `spec.md > Stack`; `spec.md > Where It Runs and How Someone Tries It`; `spec.md > Look and Feel`; `spec.md > Components` (Content API, Router, Learner app, Styling and assets)
  Build: Report the exact `npm install` download size and wait for Andy's OK, then scaffold React + Vite in `web/` with only `react`, `react-dom`, `vite` and `@vitejs/plugin-react`; add `web/src/copy.js` with the existing labels; compress the logo, teacher and AI-brain images to WebP under the agreed size; add `contentApi.js` (fetch once, validate, empty course on a bad file), a minimal router for `#/`, `#/course` and `#/modules`, the mobile-first `styles.css`, and the welcome, course-home, modules and empty-state screens; gitignore `web/node_modules/` and `web/dist/`.
  Verify (mechanical): `npm run build` completes with no errors; `npm test` passes whatever router or content tests exist; a small Node check loads the real export through `contentApi` and reports 3 modules and 18 lessons.
  Learner check: Run `npm run dev`, open the site, and look at the welcome and course-home screens. Say what feels right or wrong about colours, pictures and wording.
  Commit: `Add Soma site shell, welcome and course home`

- [x] **4. A learner can read, finish and come back**
  Becomes usable: A module opens its lesson list with titles in the chosen language and done/total progress; a lesson opens in Luganda, one button switches to English and back and keeps the reading position; `Maliriza essomo` marks it done, returns to the lesson list, and reopening the site lands on that list with ticks. Start fresh clears progress after a confirmation.
  Why now: This closes the core journey on the real site; the earlier slices proved the data and the look, so this is the behavior a learner actually uses.
  PRD ref: `prd.md > The Core Journey` (learner's path 3–7); `prd.md > Features and Behavior > Learner app` (Lesson list, Lesson reading, Completion and resume)
  Spec ref: `spec.md > Components` (Content API, Learner app); `spec.md > Data Model` (Browser storage, Visibility rules); `spec.md > Important Failure Modes`
  Build: Add done ticks and done/total progress to the existing lesson list, the lesson screen with the single language switch and `Maliriza essomo`, `soma.language` and `soma.progress` read/write through `contentApi`, resume to the last module's lesson list, Start fresh behind a confirmation, and the empty states. Keep screens presentational; no screen reads JSON or `localStorage` itself.
  Verify (mechanical): `npm test` passes for the progress and language helpers; `npm run build` completes; a Node check finishes a lesson, reloads progress and clears it.
  Learner check: Open a module, read a lesson in Luganda, switch to English and back, tap `Maliriza essomo`, see the tick, close and reopen the site, then try Start fresh.
  Commit: `Add lesson reading, progress and Start fresh`

- [x] **5. Every screen has a link and Back stays inside**
  Becomes usable: Every screen has its hash link (`#/`, `#/course`, `#/modules`, `#/module/<id>`, `#/lesson/<id>`); a direct link opens the right screen, Back returns to the previous in-app screen, and a missing or unapproved link shows the friendly not-available screen with Andy's sentence `[Lino Essomo Teliliwo: This lesson is not available.]` and an `Emabega` button — never a draft.
  Why now: Links are cross-cutting and need the screens to exist; the not-available screen carries the last Luganda placeholder, so it lands after the visible journey works.
  PRD ref: `prd.md > Features and Behavior > Learner app` (Links and Back); `prd.md > States and Boundaries`; `prd.md > Look and Feel` (Interface copy)
  Spec ref: `spec.md > Components` (Router, Placeholder text — never content); `spec.md > Important Failure Modes`; `spec.md > Decisions and Open Issues`
  Build: Finish `web/src/router.js` (`parseHash`, `routeHash`, `resolveRoute`, history entry, parent seeding for deep links), add the not-available screen, put Andy's sentence in the one `NOT_AVAILABLE_LUG` constant with `notAvailableMessage(lang)` and the `Emabega` back label in `copy.js`, add `web/src/router.test.js` and `web/src/copy.test.js`, and add the placeholder guard to the export test if any value can still carry it.
  Verify (mechanical): `npm test` passes for every route shape, case-insensitive ids, invalid and unapproved links, deep-link Back, and the placeholder appearing nowhere except `copy.js`; `npm run build` completes; a small source scan finds `[LUG:` only in `copy.js`.
  Learner check: Open `#/lesson/M1L2` directly, switch language and use Back; then open `#/lesson/NOPE` and confirm the not-available screen, Andy's sentence and the `Emabega` button.
  Commit: `Add hash links, deep links and the not-available screen`

- [x] **6. Key words with approved Luganda**
  Becomes usable: `content/glossary.csv` holds all 23 course terms with Andy's English explanations; the review page has a Glossary view where Andy chooses a handling, writes the Luganda term and explanation, then Save (no export) or Approve/Unpublish (export at once); every lesson shows a small Key words panel under its text in the current language, each term bold with its explanation below, and nothing at all when that language has no approved entries.
  Why now: This is Andy's Section 3.8 request after the Stage 1 site went live. It extends the trust kernel from lesson text to key terms, and it needs the lesson screen and the export in place to show anything.
  PRD ref: `prd.md > Features and Behavior > Learner app` (lesson reading); `prd.md > Features and Behavior > Review page` (key-term strip) — extended by Andy's Section 3.8 request: a displayable key-terms panel, not only the review hint strip.
  Spec ref: `spec.md > Data Model` (`content/glossary.csv`, Visibility rules, `approved.json`); `spec.md > Components` (Shared content store, Draft translator, Export, Publish actions, Content API, Review page, Learner app); `spec.md > The Core Journey Through the System` (You review a key term)
  Build: Add `content/glossary.csv` (23 rows from `data/glossary/glossary.csv` plus `explain_en` imported by exact `term_en` match; Luganda and `handling` empty); extend `src/course_store.py` with glossary columns, loaders, `learner_terms`, save/approve/unpublish; extend `src/export_approved.py` with per-version `keyTerms` (`{term, explanation}`; Luganda only when the row is approved and both Luganda fields are non-empty, for every handling; top-level `keyTerms` unchanged; `[LUG:` still refused); extend `src/translate_course.py` to draft only `explain_lug_draft`; add the Glossary view and term actions; normalise per-version key terms in `web/src/contentApi.js`; add `KeyWords.js`, `KEY_WORDS_LUG` and the panel styles; re-export `web/public/data/approved.json`; tests for the store, export rule, review actions, translator, normaliser and panel in both languages plus empty.
  Verify (mechanical): `python -m pytest -q` passes; `npm test` and `npm run build` pass; `python -m src.export_approved` re-exports the same lesson count; the committed `approved.json` has an English list with `{term, explanation}` and an empty Luganda list while no Luganda term is approved; the panel rendered from the real file is non-empty in English and empty in Luganda.
  Learner check: Run `npm run dev`, open a lesson in English and confirm the Key words panel under the text, each term bold with its explanation; switch to Luganda and confirm nothing shows (no term is approved yet); open `prototype/review.py`, switch to Glossary, save and approve one term, and confirm the site shows it after a reload.
  Commit: `Record the glossary in the docs and app map` (code landed first in six small commits: `01ec470`, `fd2ceb2`, `1767965`, `7253261`, `e6b4580`, `da231ac`)

## Hands-on Checkpoints

- [x] Early usable behavior explored — after slice 3, the first real site (welcome, course home, modules)
- [x] Final kick-the-tires exploration and feedback completed — 2026-11-13, whole site walked at phone and desktop width; Andy: "it all looks good and clean"

## Final Review

- [x] Final review complete — feedback resolved and learner confirms ready to ship
  - No changes requested. Mechanical check at final review: 24 web tests, 60 Python tests, `npm run build`, and the approved-only export (3 modules, 18 lessons, Luganda on every one). `python -m src.validate_data` still reports `data/test_texts/texts.csv` empty; that file feeds Kaggle evaluation, not the learner site, and is left for Andy.

## Code Tour and App Map

- [x] Learning activity complete — guided route, focused alternative, prior practice connected, or brief recap
- [x] Optional edit and transfer reflection addressed — offered (the app-map practice), not yet taken
- [x] `devpost/app-map.html` generated from finished code, checked, and shown, including a project-grounded practice to reuse

Activity and evidence: Guided code tour given in the session on 2026-11-15: export gate (`src/export_approved.py:59`, `_checked` line 33) → client load (`web/src/contentApi.js:20`) → route (`web/src/router.js:39`, `web/src/App.jsx:103`) → lesson (`web/src/screens/Lesson.jsx:32` and `handleFinish`) → tests (`tests/test_export_approved.py`, `web/src/copy.test.js`). `devpost/app-map.html` created, checked in the browser (structure confirmed), shown, and committed as `7b61f30`.
Route and stops: `web/src/main.jsx` → `web/src/App.jsx` → `web/src/contentApi.js` → `web/src/router.js` → `web/src/screens/Lesson.jsx` → `src/export_approved.py` + its tests. Reference-only for the app map's file table.
Edit outcome: Optional edit offered through the app-map practice (trace M1L2, add one notAvailable test case); not yet tried, so nothing changed.
Reflection: Offered with the practice; no personal answer recorded here.
Activity mode: Live chat tour with browser-checked app map; practice available to run at any time.

## Revisions

- The module screen shows its lesson titles read-only in slice 3, so a module button leads somewhere; slice 4 adds the done tick, progress and the tappable lesson.
- Visual polish landed between slices 3 and 4 (2026-11-12): the supplied artwork replaces the slice-3 teacher and AI-brain pictures, cards show lesson counts, reading time and a thin progress bar, course home shows a Continue card when progress exists, and the grain overlay and celebration CSS are in place. The celebration is wired to `Maliriza essomo` in slice 4, not before. Look and Feel follows `devpost/visual-style.md`.
- The old `web/src/assets/logo.webp`, `teacher.webp` and `ai_brain.webp` are unused since the visual polish. Ask Andy before removing them.
- Slice 4 placed Start fresh at the bottom of the lesson list, shown only when something is finished. Stage 0 kept it in a Streamlit sidebar, which the phone-sized site does not have; the wording and the confirmation are unchanged.
- Andy supplied the not-available sentence on 2026-11-12: `[Lino Essomo Teliliwo: This lesson is not available.]`. Slice 5 now shows her sentence in Luganda mode instead of the planned `[LUG: ...]` placeholder; the square brackets are hers, so it is never mistaken for lesson content. `CONTINUE_LUG` and `KEY_WORDS_LUG` are the only two `[LUG:` placeholders in the interface.
- Slice 6 was added on 2026-11-15 at Andy's request (Section 3.8) after the Stage 1 site was complete. Her corrections replaced the first draft of the display rule: an entry shows in Luganda when the row is approved and both approved Luganda fields are non-empty, for every `handling` value; `handling` is a record only. The third value is `kept_english_with_hint`, and Approve refuses an empty handling, term or explanation. The English explanations arrive from her attached `content/glossary_explain_en_draft.csv`, which stays untracked (not deleted); all Luganda cells stay empty until she fills them in the review page.
- A model-selection step was added on 2026-11-22 outside the Stage 1 slices (branch `agent/model-selection`, not pushed): base NLLB-200 600M vs TranslateGemma 4B, zero-shot on 30 selection-only items, scored with new laptop metrics. It changes no app screen and does not touch the approved-only gate.
- The first Kaggle run of that step (2026-11-22) exposed two bugs, fixed the same day: the meta file was written before the output folder existed, and fp16 TranslateGemma returned an empty output for every item, which the old resume logic treated as finished. The runner now creates folders before every write, retries empty rows, warns when more than 10% of outputs are empty, and has a one-item debug mode (prompt, token ids, decodes); TranslateGemma defaults to 4-bit because fp16 is a documented Gemma 3 failure mode.
