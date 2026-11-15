---
doc: spec
status: approved
---

# Soma — Technical Spec

> **Reopened 2026-11-11 — Stage 1 learner app moves to React.** This spec now describes a React + Vite learner site in `web/` reading a static `approved.json`, with Streamlit kept for the review page only. The Stage 0 Streamlit learner app (`prototype/app.py`) stays in the repo unchanged until Andy says so; its sections are marked Stage 0. Nothing is built yet.

## How This Works, In Plain Language

Soma has three small parts that share one body of content, like three rooms reading the same notebook.

- The **review page** (`prototype/review.py`, Streamlit) is your desk. It reads the lessons and module names, shows NLLB's draft beside your working copy, and writes your edits and approvals back into the CSVs. Streamlit is used for this page only.
- **Approve and Unpublish export straight away.** As soon as the CSV write succeeds, the review page runs the export and shows `Site data updated: N lessons live.` Save edits never exports. If the export fails, the approval stays saved and the page shows a clear warning with the manual command.
- The **export script** (`src/export_approved.py`) turns those CSVs into one static file, `web/public/data/approved.json`. It copies approved versions only — never a draft, a working copy, a status column or a review date.
- The **learner site** (`web/`, React + Vite, plain CSS) is the classroom. It reads `approved.json` through one module, `contentApi`, and never touches a CSV. Progress and language choice stay in the browser.
- A tiny **hash router** (`web/src/router.js`) gives every screen a link (`#/`, `#/course`, `#/modules`, `#/module/<id>`, `#/lesson/<id>`). Navigation adds a browser history entry, so the phone Back button returns to the previous screen. Routes resolve against approved-only data; a missing or unapproved lesson opens the friendly not-available screen.
- The **Stage 0 Streamlit learner app** (`prototype/app.py`) stays as it is for now, so you can compare the two.
- **Pictures** for the site live in `web/src/assets/` as compressed copies; the originals stay in `prototype/assets/`. Nothing loads a model: drafts come from Kaggle and arrive as CSV values.

Stage 1 deliberately has no backend, database, accounts or server. The kernel — only approved Luganda is visible — is enforced at the export: the script can only read the approved fields, and a test proves the exported file contains nothing else, including when no lesson is approved.

## The Core Journey Through the System

PRD ref: `prd.md > The Core Journey`.

**A learner opens Soma**
1. The browser loads the React site from `web/`; the router reads the hash and `contentApi` fetches `/data/approved.json` once.
2. `contentApi` validates the file and exposes modules, lessons and lookups by id to the screens. No screen fetches data, reads JSON or parses the hash itself.
3. The welcome screen (`#/`) shows the three compressed images from `web/src/assets/`.
4. Tapping `tugende tusome` moves to `#/course`; the course button goes to `#/modules`, a module to `#/module/<id>`, and a lesson to `#/lesson/<id>`. Each navigation adds a history entry.
5. Opening a lesson shows the Luganda version's title and text (`stage: approved`), with its key words panel underneath. The language switch shows the English version and its own key words. It is one language at a time, and the whole app follows the switch.
6. A lesson opened directly by link is checked against approved-only data: an approved id shows the lesson; a missing or unapproved id shows the not-available screen, never a draft.
7. **Finish lesson** writes the lesson id and `lastModule` into `localStorage`, then returns to `#/module/<id>`.
8. The phone Back button goes to the previous screen. On a direct deep link, the app seeds the parent screen as the previous entry, so Back stays inside Soma.
9. Opening the site with no hash and saved progress lands on the last lesson list; an explicit `#/` stays on welcome. `contentApi` reads `localStorage`, and finished lessons are ticked.
10. If `modules` is empty or the file is missing, the site shows "Amasomo gategekebwa" and nothing else.

**You review a lesson**
1. `prototype/review.py` reads all three CSVs and groups lessons by module, drafts first.
2. You open a lesson: English left, Luganda right (`edited_lug` if it exists, else `draft_lug`), key-term strip below.
3. **Save edits** writes the text box into `edited_lug` (or `title_lug_edited`) and leaves everything else untouched.
4. **Approve** copies `edited_lug` into `approved_lug`, copies `title_lug_edited` into `title_lug_approved`, and sets the lesson `status` to `approved`.
5. **Unpublish** sets the lesson `status` back to `draft` and keeps the approved text stored.
6. Editing an approved lesson changes only the working-copy fields; the learner keeps the last approved text, and the list shows `Approved, edited since`.
7. After Approve or Unpublish, the page exports immediately and shows `Site data updated: N lessons live.` Save edits does not export. If the export fails, the approval is already saved, a warning says the site data did not update, and it names `python -m src.export_approved` as the fallback.

**You review a key term**
1. The sidebar switches the review page to the Glossary view, which lists every term with its status and handling choice.
2. You open a term: the English term and explanation are on the left; on the right are the handling choice, the Luganda term box (working copy if present) and the Luganda explanation box (your working copy if present, else the NLLB draft).
3. **Save edit** writes `handling`, `term_lug_edited` and `explain_lug_edited` and never exports.
4. **Approve** refuses an empty handling choice or an empty Luganda term or explanation. Otherwise it copies both working copies into the approved columns, sets the term `status`, and exports immediately.
5. **Unpublish** sets the term back to `draft` and keeps the approved Luganda; learners stop seeing it at once.
6. If a term stays in English, you type the English word (or English plus a bracketed Luganda hint) into the Luganda term box and approve it like any other term. `handling` records that decision but never changes what is displayed.

## Stack

Python side (outside `web/`):
- **Python** (the project's existing environment, `requirements.txt`), **pandas ≥ 2.0** for reading and writing CSV, **Streamlit ≥ 1.30** for the review page, **pytest ≥ 7.0** for tests.
- The export script is standard library plus `src/course_store.py`; no new Python package.
- **NLLB-200** drafts the Luganda, but only on Kaggle. The base model is the default; the fine-tuned model is an option: `python -m src.translate_course --model base` (or `finetuned`). This laptop never loads a model.

Learner site in `web/`:
- **React** with **Vite** and plain **CSS**. Minimal dependencies: `react` and `react-dom` at runtime; `vite` and `@vitejs/plugin-react` for development only.
- No routing package, no UI kit, no CSS framework, no state library. A small hand-written hash router in `web/src/router.js` handles links and Back; it uses the browser's own history.
- Router tests run on Node's built-in `node:test`; no extra test package.
- Node and npm are used only inside `web/`. Install size is reported to Andy and confirmed before `npm install` runs.
- Docs: [React](https://react.dev/), [Vite](https://vite.dev/guide/), [Streamlit](https://docs.streamlit.io/), [pandas](https://pandas.pydata.org/docs/), [pytest](https://docs.pytest.org/).

## Where It Runs and How Someone Tries It

- Runs locally on the Windows laptop. The learner site needs no API keys, no network and no GPU.
- Review page: `python -m streamlit run prototype/review.py` → open the local URL Streamlit prints.
- Export: `python -m src.export_approved` → writes `web/public/data/approved.json`. The review page also runs this automatically after Approve or Unpublish.
- Learner site, first time only: `cd web` then `npm install`, after Andy approves the install size.
- Learner site: `cd web` then `npm run dev` → open the local URL Vite prints.
- Production build: `cd web` then `npm run build` → `web/dist/`; deploy only that folder. The repository stays private.
- Tests: `python -m pytest -q`; site router tests: `cd web` then `npm test` (Node's built-in runner, no extra package).
- The demo is recorded locally. The screens, the phone Back button and two direct links are checked in a browser.
- Stage 0 learner app, unchanged for now: `python -m streamlit run prototype/app.py`.

Draft translation runs on Kaggle only, with a GPU. Exact cell to paste into a Kaggle notebook (it clones the private repo, installs the GPU list, fills only the empty draft cells, then pushes the CSVs back):

```python
from kaggle_secrets import UserSecretsClient
TOKEN = UserSecretsClient().get_secret("GITHUB_TOKEN")
%cd /kaggle/working
!git clone https://{TOKEN}@github.com/andrinawatsemba/cross-lingual-simplification-luganda.git
%cd /kaggle/working/cross-lingual-simplification-luganda
!pip -q install -r requirements-gpu.txt
!python -m src.translate_course --model base
!git add content
!git commit -m "Add NLLB drafts" || echo "nothing new to commit"
!git push
```

Use `--model finetuned` only after `models/nllb-lug-ft` has been produced and pushed to Kaggle as a dataset.

## Look and Feel

Carried forward from `prd.md > Look and Feel` and `scope.md > Inspiration & Identity`:

- **Mobile-first design system**: one column, full-width cards, generous spacing, one button style. Designed at phone width first, then it widens comfortably.
- **Palette**: tech blue `#1F4E79`, Africa brown `#8B5A2B`, warm background `#FAF6EF`. CSS custom properties hold the palette and spacing.
- **Type**: serif headings (Georgia with a system serif fallback), large simple body text (about 18–20 px), a calm reading width.
- **Pictures**: the same logo, teacher and AI-brain images, compressed for the web (target roughly under 150 KB each, WebP), served from `web/src/assets/`. The teacher keeps the gentle bob and the brain the gentle breathe, using CSS.
- **Interface copy**: short and plain. Every Luganda label is copied exactly from the current learner app: `yiga mululimi lwo`, `tugende tusome`, `Okumanya Manyi`, `emisomo`, `Artificial Intelligence (amagezi agakolebwa Kompyuta)`, `Emabega`, `Maliriza essomo`, `Tandika obuggya`, `Sazaamu`, `Yee, tandika buggya`, `Amasomo gategekebwa`, `Kino kijja okusiimuula by’otuseeko ku kyuma kino.` The build never writes or changes Luganda. Andy supplied the not-available message on 2026-11-12; Luganda mode shows it exactly as `[Lino Essomo Teliliwo: This lesson is not available.]` in a visibly bracketed style.
- The review page keeps its Streamlit styling; the Stage 0 Streamlit learner app keeps its current styling.

## Components

### Shared content store — `src/course_store.py`
Reads and writes `content/modules.csv`, `content/course.csv` and `content/glossary.csv`.
- `load_modules()` / `load_lessons()` / `load_glossary_terms()` — read with all columns as text, check the expected headers, and raise a clear error if a file or column is missing.
- `learner_modules()` / `learner_lessons(module_id)` / `learner_terms()` — return only approved rows and only the approved fields. This is the kernel; the Stage 0 learner app and the export both go through it. A term is visible only when its row is approved and both `term_lug_approved` and `explain_lug_approved` are non-empty.
- `review_rows()` — the full rows for the review page, grouped by module with drafts first.
- `save_lesson_edit()` / `save_module_edit()` / `save_term_edit()` — write the working-copy fields only.
- `approve_lesson()` / `approve_module()` / `approve_term()` — copy working copies into approved fields, set status, set `reviewed_at`. `approve_term()` refuses an empty or unknown `handling`, an empty Luganda term, or an empty Luganda explanation.
- `unpublish_lesson()` / `unpublish_term()` — set status `draft`, keep the approved text.
- `reset_lesson_to_draft()` / `reset_module_to_draft()` — reload the NLLB draft into the editor.
- Every write goes to a temporary file and is then swapped into place, so a crash cannot leave a half-written CSV.
- The CSVs may start with a byte-order mark because they were edited in a spreadsheet; reading them with `utf-8-sig` keeps the first column name intact.

PRD ref: `prd.md > Review page`, `prd.md > Learner app`.

### Draft translator — `src/translate_course.py`
Fills the empty Luganda draft cells with NLLB, and does nothing else.
- `--model` takes `base` (default) or `finetuned`, and picks `models.nllb` or `models.nllb_finetuned` from `config/settings.yaml`.
- For each lesson it drafts `draft_lug` from `text_en` and `title_lug_draft` from `title_en`; for each module it drafts `module_lug_draft` from `module_en`; for each glossary row it drafts `explain_lug_draft` from `explain_en`.
- It never drafts the Luganda term form: whether a term is translated or kept in English is Andy's decision.
- It fills only cells that are empty. It never writes `edited_lug`, `approved_lug`, `title_lug_edited`, `title_lug_approved`, `module_lug_edited`, `module_lug_approved`, `term_lug_edited`, `term_lug_approved`, `explain_lug_edited`, `explain_lug_approved`, or `handling`, and never changes `status`.
- Translation runs on Kaggle (see **Where It Runs**). Locally the script is tested with a fake translator function, so no model is loaded on this laptop.

PRD ref: `prd.md > The Core Journey` (Andy's path 1), `prd.md > Look and Feel` (Luganda titles follow the switch).

### Export — `src/export_approved.py`
One command, `python -m src.export_approved`, turns the CSVs into the only file the learner site reads. The same work is available as a function, `export_approved()`, so the review page can call it.
- Reads all three CSVs through `src/course_store.py` and writes `web/public/data/approved.json` atomically (temporary file, then swap). That file is committed to the private repo; it is the site's data.
- Selects only visible modules and lessons: a module with `status=approved`, a non-empty approved Luganda name, and at least one visible lesson; a lesson with `status=approved` and a non-empty `approved_lug`.
- Emits an English version and a Luganda version per module and lesson, each an object with its text (or name) and `stage: "approved"`. The Luganda title falls back to the English title when `title_lug_approved` is empty, matching the Stage 0 app.
- Adds `keyTerms` to each lesson version as a list of `{term, explanation}` objects. The English list uses `term_en` and `explain_en` for every term in `key_terms`. The Luganda list is built only from approved glossary rows whose `term_lug_approved` and `explain_lug_approved` are both non-empty — for every `handling` value — and a term that is not approved there is simply left out of the Luganda list, never replaced with English or a placeholder.
- Keeps the lesson-level `keyTerms` list of English strings unchanged for backward compatibility.
- Copies approved values only. `draft_lug`, `edited_lug`, `title_lug_draft`, `title_lug_edited`, `module_lug_draft`, `module_lug_edited`, the CSV `status` column and `reviewed_at` never appear in the file.
- Zero approved lessons is still a valid file: `"modules": []`.
- Returns the number of lessons written, which the review page uses in its message.
- No model and no network. If writing fails, the error is raised, the old `approved.json` stays in place, and nothing else is changed. The CLI reports the error and exits non-zero.
- A missing CSV or renamed column fails loudly with the file or column named, instead of exporting an empty site.
- The command remains the manual fallback when an automatic export fails.

PRD ref: `prd.md > What We're Building`, `scope.md > The POC Boundary` (Stage 1 boundary).

### Publish actions — `src/review_actions.py`
The small layer the review page calls after a decision, so the flow is testable without Streamlit.
- `approve_and_export(lesson_id)` saves the approval through `course_store`, then calls `export_approved()`.
- `unpublish_and_export(lesson_id)` does the same for Unpublish.
- `approve_term_and_export(term_id)` / `unpublish_term_and_export(term_id)` do the same for a glossary entry.
- Each returns `{ok, lessons, error}`: `lessons` is the live count on success; on failure `error` carries a short message for the page.
- A failed export never rolls back the approval or the unpublish — the CSV decision stands, and the learner site keeps the last good `approved.json`.
- `save_lesson_edit` and `save_term_edit` are not part of these actions and never trigger an export.

PRD ref: `prd.md > Review page` (Approving and unpublishing).

### Content API — `web/src/contentApi.js`
The only module the screens use for data.
- Fetches `/data/approved.json` once, validates it, and exposes plain objects: the course, modules, a module's lessons, and one lesson.
- Keeps each lesson version's `keyTerms` as a list of `{term, explanation}` objects, dropping entries missing either part; older site data without them normalises to an empty list.
- Exposes lookups by id (`getModuleById`, `getLessonById`) that return only approved modules or lessons, or `null`. Route resolution uses these, so a draft id can never resolve.
- Owns the learner's language choice and progress: reads and writes `localStorage` (`soma.language` and `soma.progress`), treats missing or corrupt values as Luganda and empty progress.
- A missing or malformed `approved.json` returns an empty course, so the site shows the preparation screen instead of an error.
- Components import only `contentApi`. Replacing it with a FastAPI + PostgreSQL client later changes this file, not the screens.

PRD ref: `prd.md > Product Decisions` (Stage 1 platform decisions).

### Router — `web/src/router.js`
- Hash routes: `#/` welcome, `#/course`, `#/modules`, `#/module/<moduleId>`, `#/lesson/<lessonId>`. The hash uses lower case; ids match content ids case-insensitively (`#/lesson/m1l2` finds `M1L2`).
- `parseHash()` returns a route object or a not-found route; `routeHash()` builds links; `resolveRoute(course, route)` returns the screen with its approved data, or the not-available state.
- Navigation sets `window.location.hash`, which adds a history entry; a `hashchange` listener re-resolves. The phone Back button therefore moves through screens rather than leaving the app.
- A direct deep link seeds its parent in history (for example the module list before a lesson), so Back always has an in-app destination.
- `notAvailable` renders the friendly card with a back button labelled `Emabega` and the course button. In Luganda mode its message is Andy's sentence `[Lino Essomo Teliliwo: This lesson is not available.]`; in English mode it is "This lesson is not available." No lesson text is passed to it, so a draft cannot leak through a route.
- Finish lesson routes to `#/module/<id>`; Start fresh routes to `#/`.

PRD ref: `prd.md > Learner app` (Links and Back), `prd.md > States and Boundaries`.

### Placeholder text — never content
- One constant, `NOT_AVAILABLE_LUG` in `web/src/copy.js`, holds Andy's sentence exactly: `[Lino Essomo Teliliwo: This lesson is not available.]` (supplied 2026-11-12). The square brackets are part of her wording; the dashed outline and muted text are the screen's style, so it reads as a message rather than lesson content.
- Any Luganda the interface still needs but Andy has not supplied keeps the `[LUG:` placeholder form. `CONTINUE_LUG` (the Continue card) and `KEY_WORDS_LUG` (the key words panel heading) are the two left, and `web/src/copy.js` is the only file allowed to contain `[LUG:`.
- `copy.js` exports the labels for both languages (including the back label, `Emabega` / "Back"), `notAvailableMessage(lang)` and `keyWordsLabel(lang)`: Andy's sentence and heading for `"lug"`, plain English for `"eng"`. The screens only render what those exports return.
- It renders only on the not-available screen, only in Luganda mode. It never appears in a lesson title or body and is never stored in `localStorage` or `approved.json`.
- `src/export_approved.py` refuses any content value containing `[LUG:` and names the CSV column, so a forgotten placeholder can never reach learners.
- Tests: `notAvailableMessage` returns Andy's exact sentence only for Luganda and plain English otherwise; a source scan finds `[LUG:` in `copy.js` only; the export rejects it.

PRD ref: `prd.md > Look and Feel` (Interface copy), `prd.md > Learner app` (Links and Back).

### Progress store — `src/progress.py` (Stage 0)
- `load()` / `save()` / `clear()` for `data/progress.json`.
- Shape: `{"completed": ["M1L1", "M1L2"], "last_module": "M1"}`.
- A missing or unreadable file is treated as empty progress, never an error screen.
- Start fresh deletes the file after a confirmation.
- The React site does not use this file; `contentApi` keeps progress in the browser. It stays because the Stage 0 Streamlit learner app still uses it.

PRD ref: `prd.md > Completion and resume`.

### Learner app — `web/` (Stage 1)
React + Vite, plain CSS. `App.jsx` holds the current screen (`welcome`, `home`, `modules`, `lessons`, `lesson`, `notAvailable`) and the language; the screens are presentational and get everything through `contentApi`.
- Welcome: images, your strings, `tugende tusome`.
- Course home: tagline, `Okumanya Manyi`, `emisomo`, brain image, course button.
- Modules: visible modules from `contentApi`, in order.
- Lesson list: titles in the chosen language, tick for completed, done/total progress.
- Lesson: one language at a time with a single switch button, text in the chosen version, a small **Key words** panel under the text showing each term in bold with its explanation directly below (current language only, hidden when empty), and **Maliriza essomo** at the bottom.
- Not available: the friendly card with the `Emabega` back button and the placeholder/English message from `copy.js`; it never receives lesson text.
- Empty state: when no module or lesson is visible, `Amasomo gategekebwa`.
- Start fresh in the same place as today, behind a confirmation; it clears only progress.
- The chosen language and the completed list survive a reload through `localStorage`.

PRD ref: `prd.md > Learner app`, `prd.md > Empty states`.

### Learner app — `prototype/app.py` (Stage 0, unchanged)
One Streamlit file with five screen functions: welcome, course home, modules, lesson list, lesson. It reads the CSVs directly through `course_store` and keeps progress in `data/progress.json`. It stays exactly as it is until Andy says to remove it; do not edit it while building Stage 1.

PRD ref: `prd.md > Learner app` (Stage 0 reference).

### Review page — `prototype/review.py`
One Streamlit file. The list groups lessons by module and sorts drafts first. Each module group has a small module-name editor above its lessons (English, working copy, Save, Approve). Each lesson row opens the review view.
- Comparison: English left, Luganda right (working copy if present, else draft).
- Empty draft: when `draft_lug` (or the draft title/module name) is empty, the box opens empty and a note says "No machine draft for this lesson." Nothing else on the page breaks.
- Key-term strip: for every glossary term in the English text, mark present or missing in the current Luganda text; missing terms are flagged. Reuses `src/error_tagging.py`'s glossary loader and normaliser. Hints only — nothing is auto-corrected or auto-approved.
- Buttons: Save edits, Reset to NLLB draft, Approve, Unpublish.
- Save edits writes the working copy only; it never triggers an export.
- Approve and Unpublish call `src/review_actions.py`. On success the page shows `Site data updated: N lessons live.` (`1 lesson live` when the count is one). On failure it shows a clear warning: the approval is saved, the site data did not update, and Andy should run `python -m src.export_approved`. Nothing is rolled back.
- Status tags: Draft, Approved, `Approved, edited since` (working copy differs from the approved field).
- Glossary view, chosen in the sidebar: a list of every term with its status and `handling` choice; opening one shows the English term and explanation beside a `handling` choice and the Luganda term and explanation boxes (working copy if present, else the NLLB explanation). Save edit writes the working copy only and never exports; Approve and Unpublish call `src/review_actions.py` and export immediately. Approve refuses an empty handling choice or an empty Luganda term or explanation.

PRD ref: `prd.md > Review page`.

### Styling and assets — `web/src/styles.css`, `web/src/assets/`
- `web/src/styles.css` holds the palette and spacing variables, the mobile-first layout, serif headings, full-width cards and the one button style. No CSS framework.
- `web/src/assets/` holds compressed copies of the logo, teacher and AI-brain images (WebP, target roughly under 150 KB each). The originals stay in `prototype/assets/`.
- The teacher keeps a gentle CSS bob and the brain a gentle breathe.
- Image compression is a one-time build step; the site only loads the files.
- The Stage 0 Streamlit learner app keeps `prototype/ui.py` and `prototype/assets/` exactly as they are.

PRD ref: `prd.md > Look and Feel`.

### Tests — `tests/test_review_actions.py`, `tests/test_export_approved.py`, `tests/test_glossary_store.py`, `tests/test_glossary_review.py`, `tests/test_learner_visibility.py`, `tests/test_review_flow.py`, `tests/test_progress.py`, `tests/test_translation_script.py`
- Approve exports: `approve_and_export` sets the approval in the CSV and writes `approved.json`; the returned `lessons` count matches the lessons in the file.
- Unpublish exports: `unpublish_and_export` removes the lesson from the file and returns the smaller count.
- Save edits does not export: after `save_lesson_edit`, the `approved.json` bytes are unchanged and no export is attempted.
- Export failure keeps the decision: with the export writer forced to raise, the lesson is still approved in the CSV, the action returns `ok: False` with an error, the old `approved.json` is untouched, and the manual `python -m src.export_approved` still succeeds afterwards.
- Manual fallback: the CLI writes the same file from temporary content.
- Export: with temporary CSVs holding an approved lesson, a draft lesson and an approved lesson with an edited working copy, the exported JSON contains the approved lesson only; no draft or working-copy text, no `status` or `reviewed_at` key appears anywhere in the file.
- Export, key terms: English versions carry `{term, explanation}` for every lesson term; Luganda versions carry only glossary entries whose row is approved and whose Luganda term and explanation are both non-empty, for all three `handling` values; an entry with only the term approved is left out. A glossary placeholder in any language stops the export.
- Glossary store: only empty cells load as `""` (not NaN), save edit leaves draft and approval untouched, approve copies both Luganda sides and sets `reviewed_at`, approve refuses an empty handling, an empty term or an empty explanation, unpublish keeps the approved Luganda, and an unknown term is refused.
- Glossary review: Approve exports the term immediately; Unpublish removes it from the site but keeps the approved Luganda; a missing handling keeps the term draft and leaves the site file untouched; Save edit never exports.
- The committed site file, exact path: the safety test reads the real `web/public/data/approved.json` without writing to it, checks every key against an allow-list of approved-only keys, checks every version says `stage: "approved"`, and fails if a draft, working-copy, status or review-date key appears.
- The committed site file is current: a fresh export from `content/` into a temporary folder must equal the committed file (line endings normalised); if it differs, the test fails and names `python -m src.export_approved`.
- Key words panel: `web/src/KeyWords.test.js` renders the panel in both languages and proves it renders nothing when the current language has no approved entries; `contentApi` normalises `{term, explanation}` entries and drops incomplete ones.
- Default output path: the export's default destination is exactly `web/public/data/approved.json`.
- Export, zero approved: with lessons present but none approved, the file is still written and the `modules` list is empty — a valid file the site can read.
- Export, multilingual shape: each included module and lesson has an English and a Luganda version, each marked `stage: "approved"`, and the Luganda title falls back to English when the approved title is empty.
- Export, placeholder guard: if any exported value contains `[LUG:`, the export fails with a message naming the CSV column and leaves the old file in place.
- Learner visibility: with a temporary pair of CSVs containing a draft lesson, an edited-but-approved lesson, and an approved lesson, the learner view returns only the approved lesson, and no draft or working-copy text appears anywhere.
- Zero approved lessons: with lessons present but none approved, the Streamlit learner view is empty — no error and no draft.
- Hidden module: a module without an approved name or without approved lessons never appears.
- Review flow: save edits leaves approved untouched; approve copies working copy; unpublish hides the lesson; reset restores the NLLB draft; an empty draft opens an empty box with the note.
- Translation script: a fake translator returns a fixed marker; only empty draft cells are filled (lesson text, titles, module names, glossary explanations), and edited or approved fields are never changed. The test never imports torch or transformers.
- Progress (Stage 0): finish, reload, and start fresh behave as described.
- Key terms: a missing glossary term is flagged; a present one is not.
- Tests build their own temporary files and never write to `content/` or to `web/public/data/`.

Site tests — `web/src/router.test.js` and `web/src/copy.test.js`, run with `npm test` (Node's built-in runner):
- Every route shape parses, and an unknown hash opens the not-available screen.
- Opening with no hash and a saved `lastModule` lands on that module's lesson list; an explicit `#/` stays on welcome.
- An approved lesson id opens that lesson; `#/lesson/m1l2` matches `M1L2`; a lesson id that is missing or not approved opens not available and receives no lesson text.
- A module id with no approved lessons opens not available.
- Navigation adds a history entry, Back returns to the previous screen, and a direct deep link seeds its parent so Back does not leave the site.
- Finish lesson routes to the module list.
- `notAvailableMessage("lug")` returns exactly `[LUG: This lesson is not available.]`; `notAvailableMessage("eng")` returns "This lesson is not available."; the back label is `Emabega` in Luganda and "Back" in English; a source scan finds `[LUG:` nowhere except the one constant in `copy.js`.

PRD ref: `prd.md > Features and Behavior`, `scope.md > The POC Boundary`.

## Data Model

### `content/modules.csv` — one row per module

| column | meaning |
|---|---|
| `module_id` | short id, e.g. `m1` |
| `module_order` | 1–3 in the PoC |
| `module_en` | English module name |
| `module_lug_draft` | name NLLB wrote |
| `module_lug_edited` | your working copy |
| `module_lug_approved` | the name learners may see |
| `status` | `draft` or `approved` |

### `content/course.csv` — one row per lesson

| column | meaning |
|---|---|
| `lesson_id` | short id |
| `module_id` | which module it belongs to |
| `lesson_order` | position inside the module |
| `title_en` | English title |
| `title_lug_draft` | title NLLB wrote |
| `title_lug_edited` | your working-copy title |
| `title_lug_approved` | the title learners may see |
| `text_en` | English lesson text |
| `draft_lug` | lesson draft from NLLB, never overwritten |
| `edited_lug` | your working-copy lesson text |
| `approved_lug` | the lesson text learners may see |
| `status` | `draft` or `approved` |
| `key_terms` | glossary terms found in the lesson |
| `reviewed_at` | last approval date |

### `content/glossary.csv` — one row per glossary term

| column | meaning |
|---|---|
| `term_id` | short slug, e.g. `machine-learning` |
| `term_en` | the English term, matched exactly against `key_terms` |
| `explain_en` | plain-English explanation; no approval needed |
| `handling` | Andy's decision: `translated`, `kept_english` or `kept_english_with_hint`; a record only, it does not change what is displayed |
| `term_lug_draft` | reserved for a model draft of the term form; empty today, because NLLB does not draft term forms |
| `term_lug_edited` | Andy's working copy of the term |
| `term_lug_approved` | the term learners may see |
| `explain_lug_draft` | explanation NLLB drafted from `explain_en` |
| `explain_lug_edited` | Andy's working copy of the explanation |
| `explain_lug_approved` | the explanation learners may see |
| `status` | `draft` or `approved` |
| `reviewed_at` | last approval date |

All 23 terms used in `course.csv` have a row, and no row is unused. Every Luganda cell starts empty; NLLB fills only empty `explain_lug_draft` cells on Kaggle, and only Andy writes the edited and approved cells.

### Visibility rules
- A module is visible when `status` is `approved`, `module_lug_approved` is not empty, and at least one of its lessons is visible.
- A lesson is visible when its `status` is `approved` and `approved_lug` is not empty.
- A glossary term is visible in Luganda when its `status` is `approved`, `term_lug_approved` is not empty, and `explain_lug_approved` is not empty. This holds for every `handling` value; `handling` is only a record of Andy's decision.
- The export reads only approved fields plus the English source fields (`title_en`, `text_en`, `module_en`, `term_en`, `explain_en`, `key_terms`); the Stage 0 Streamlit app reads the same approved fields through `course_store`. Neither reads `draft_lug`, `edited_lug`, any `*_draft`, or any `*_edited` for learner output.
- The review page never writes `draft_lug`, `title_lug_draft`, `module_lug_draft` or `explain_lug_draft`.

### `web/public/data/approved.json` — the learner site's only data file
Shape (values are placeholders, not real content):

```json
{
  "schemaVersion": 1,
  "defaultLanguage": "lug",
  "languages": ["lug", "eng"],
  "modules": [
    {
      "id": "M1",
      "order": 1,
      "versions": {
        "eng": { "name": "<English module name>", "stage": "approved" },
        "lug": { "name": "<approved Luganda module name>", "stage": "approved" }
      },
      "lessons": [
        {
          "id": "M1L1",
          "order": 1,
          "keyTerms": ["<English glossary term>"],
          "versions": {
            "eng": {
              "title": "<English title>",
              "text": "<English text>",
              "stage": "approved",
              "keyTerms": [
                { "term": "<English term>", "explanation": "<plain-English explanation>" }
              ]
            },
            "lug": {
              "title": "<approved Luganda title>",
              "text": "<approved Luganda text>",
              "stage": "approved",
              "keyTerms": [
                { "term": "<approved Luganda term>", "explanation": "<approved Luganda explanation>" }
              ]
            }
          }
        }
      ]
    }
  ]
}
```

- Stage 1 writes `stage: "approved"` on every version. The shape leaves room for `draft` and `edited` versions later, but the exporter never emits them.
- `versions.<lang>.keyTerms` is always present; it is an empty list for a lesson whose terms have no approved Luganda. The lesson-level `keyTerms` list of English strings is kept from the first export, unchanged.
- No `status`, `reviewed_at`, `handling`, draft or working-copy key appears anywhere in the file.
- With nothing approved, the file is valid and reads `"modules": []`.
- The file is generated by `src/export_approved.py`, never edited by hand.

### Browser storage — `localStorage` (Stage 1)
- `soma.language`: `"lug"` (default) or `"eng"`.
- `soma.progress`: `{"completed": ["M1L1"], "lastModule": "M1"}`.
- Missing or corrupt values fall back to Luganda and empty progress.
- Start fresh clears `soma.progress`; the language choice stays.
- Read and written only through `contentApi`.

### `data/progress.json` — Stage 0 device progress
- `completed`: list of finished lesson ids.
- `last_module`: the module whose lesson list the learner returns to.
- Lives on the device, is gitignored, and is cleared by Start fresh.
- Used by the Stage 0 Streamlit learner app only; the React site uses `localStorage`.

### When someone leaves and comes back
- Content changes are saved to CSV immediately by the review page. The learner site sees them only after `approved.json` is exported again; a deployed copy also needs a rebuild.
- Progress and language choice survive a reload through `localStorage`; screen position does not (the learner returns to the lesson list).

## File Structure

```
cross-lingual-simplification-luganda/
├── content/
│   ├── modules.csv            # module names, three Luganda stages
│   ├── course.csv             # lessons, three Luganda stages
│   └── glossary.csv           # key terms and explanations, three Luganda stages
├── data/
│   └── progress.json          # Stage 0 device progress (gitignored)
├── prototype/
│   ├── app.py                 # Stage 0 learner app, unchanged
│   ├── review.py              # review page (Streamlit)
│   ├── ui.py                  # Stage 0 palette, CSS, helpers
│   └── assets/
│       ├── logo.png
│       ├── teacher.png
│       └── ai_brain.png
├── src/
│   ├── course_store.py        # CSV read/write + approved-only view
│   ├── export_approved.py     # CSVs -> approved.json, approved fields only
│   ├── review_actions.py      # approve/unpublish then export, for the review page
│   ├── progress.py            # Stage 0 progress.json read/write/clear
│   ├── translate_course.py    # NLLB fills empty draft cells (Kaggle only)
│   └── error_tagging.py       # glossary helpers (reused)
├── web/
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   ├── public/
│   │   └── data/approved.json # generated export, approved fields only
│   └── src/
│       ├── main.jsx
│       ├── App.jsx            # renders the screen chosen by the router
│       ├── router.js          # hash routes, history, route resolution
│       ├── router.test.js     # node:test, run with npm test
│       ├── contentApi.js      # the only data doorway for screens
│       ├── copy.js            # UI labels; holds the [LUG: ...] placeholders
│       ├── copy.test.js       # node:test for the placeholder guard
│       ├── KeyWords.js        # small term + explanation panel for a lesson
│       ├── KeyWords.test.js   # node:test, renders both languages and empty
│       ├── screens/           # welcome, home, modules, lessons, lesson, not available
│       ├── styles.css         # mobile-first design system
│       └── assets/            # compressed logo, teacher, AI brain
├── tests/
│   ├── test_review_actions.py
│   ├── test_export_approved.py
│   ├── test_glossary_store.py
│   ├── test_glossary_review.py
│   ├── test_learner_visibility.py
│   ├── test_review_flow.py
│   ├── test_progress.py
│   └── test_translation_script.py
└── devpost/                   # planning docs
```

`web/node_modules/` and `web/dist/` are generated and must be gitignored when the site is built. `web/public/data/approved.json` is generated too, but it is committed to the private repo so a static host can deploy it; it contains approved text only.

## External Services and Dependencies

- No APIs, keys, accounts, databases or server in Stage 1. The learner site talks to one static file.
- Python dependencies are the existing `requirements.txt`: pandas, Streamlit, pytest. The export adds no package.
- The learner site adds npm packages only inside `web/`: `react` and `react-dom` at runtime, `vite` and `@vitejs/plugin-react` for development. No routing package, UI kit or CSS framework; the hash router is hand-written and tested with Node's built-in test runner.
- **Before `npm install` runs, the download size is reported to Andy and she confirms it.** Rough expectation: a few hundred MB in `web/node_modules/`, mostly build tooling; the exact figure is checked at install time.
- The only model dependency is NLLB-200 on Kaggle, through `requirements-gpu.txt` (transformers, sentencepiece). The Kaggle notebook needs Internet on, a GPU accelerator, and the existing `GITHUB_TOKEN` secret so it can clone and push the private repo.
- Deployment is a static build of `web/` only (`web/dist/`). The repository stays private; the review page is not deployed.
- Image compression happens once during the build, not when the site runs.

## Important Failure Modes

- **A CSV is missing or a column is renamed** → the export fails with a clear message naming the file or column, and the old `approved.json` stays in place; the review page shows a plain error. No traceback on a learner screen.
- **`approved.json` is missing or malformed** → `contentApi` returns an empty course and the site shows `Amasomo gategekebwa`; it never crashes or shows a draft.
- **A hash link is unknown, misspelled, or points at a missing or unapproved lesson or module** → the friendly not-available screen; never a blank page and never a draft.
- **A `[LUG: ...]` placeholder is left in a content field** → the export refuses it, names the CSV column, and keeps the old `approved.json`; a bracketed placeholder never reaches a learner.
- **The automatic export fails after Approve or Unpublish** → the CSV decision is saved and stays saved, the old `approved.json` is untouched, the review page shows a warning naming the manual command, and Andy can rerun `python -m src.export_approved`.
- **The export has not been run after a change made outside the review page** → the site keeps showing the last approved content until the export (and, for a deployed copy, a rebuild) runs.
- **A save fails or the app closes mid-write** → the temporary-file swap means the old CSV stays intact; the review page shows a message and the status does not change.
- **`localStorage` is empty, blocked or corrupt** → treated as no progress and the Luganda default; the learner can Start fresh.
- **A lesson has no machine draft yet** → the review page opens an empty Luganda box with "No machine draft for this lesson."; the learner never sees it until it is approved and exported.
- **No approved content yet** → the empty state, never a draft.

## What Was Simplified and Why

- **One static `approved.json` instead of a backend** — 8–10 lessons need no server; the kernel is enforced once at export, and a backend can replace `contentApi` later without touching the screens.
- **Commit the generated file** — a static host cannot run Python, so `web/public/data/approved.json` lives in the private repo; it holds approved text only, and the safety test checks that exact file.
- **`contentApi` as the only data doorway** — a little indirection now saves rewriting every screen when FastAPI + PostgreSQL arrives.
- **`localStorage` instead of accounts** — proves progress and language choice without auth; Start fresh covers a shared device.
- **No JavaScript test framework** — router tests use Node's built-in `node:test`; the export and approved-only rules stay in Python. No extra install.
- **A hand-written hash router instead of a routing package** — the routes are five shapes; the browser's own history gives Back, and a static host needs no configuration.
- **Two CSV files** instead of a database — one reviewer, one writer; a database adds setup with no benefit for 8–10 lessons.
- **Local JSON progress** instead of accounts — proves continuation and shared-device reset without auth, which the PoC does not need. (Stage 0 Streamlit app; the React site uses `localStorage`.)
- **A Finish lesson button** instead of scroll detection — Streamlit cannot reliably detect reaching the end; the button is honest and testable. Tradeoff: one tap where the PRD first imagined none.
- **Generated still images with a CSS wave** instead of a true GIF — a hand-coded animation would look crude and add size for no product gain.
- **Base NLLB by default** instead of waiting for the fine-tune — `--model finetuned` is one flag away when the model is ready, and Andy's review is the safety net either way.
- **Drafts imported from Kaggle** instead of running NLLB in the app — keeps the app light and model-free.
- **No quizzes** — deferred in the PRD; they would multiply the Luganda review work.

## Decisions and Open Issues

**Learner choices**
- One `content/modules.csv` and one `content/course.csv`, with three Luganda stages for lesson text, lesson titles and module names — so no machine title can reach a learner without approval.
- Module names are approved once, on the module's own row and editor, not repeated per lesson.
- Progress on the device in `data/progress.json`, with Start fresh.
- Finish lesson button for completion.
- Generated images for the teacher and AI brain; logo converted from the attached file.
- New `content/`, `prototype/assets/` and the four test files.
- Drafts come from base NLLB by default; `src/translate_course.py --model base|finetuned` picks the model, and the script fills only empty draft cells.
- The translation script also drafts lesson titles and module names, never only the lesson text.
- The review page copes with a missing machine draft: empty box and the note "No machine draft for this lesson."
- The learner app is proven to show nothing when no lesson is approved.

**Stage 1 learner site (decided 2026-11-11)**
- React + Vite + plain CSS in `web/`, minimal dependencies; Node and npm only inside `web/`.
- Streamlit is kept for the review page; `prototype/app.py` stays unchanged until Andy says so.
- The learner site reads one static `approved.json`; no backend, database or accounts.
- `src/export_approved.py` copies approved versions only, with a test that also covers zero approved lessons and checks the committed `web/public/data/approved.json` itself.
- Approve and Unpublish trigger the export automatically and report the live lesson count; Save edits never exports; the manual command remains the fallback.
- A lesson has versions per language, each with a stage; Stage 1 exports approved versions only and keeps the current Luganda columns working.
- One `contentApi` module is the only data access for screens, so FastAPI + PostgreSQL can replace it later.
- Every screen has a hash link; a small hand-written router handles Back and deep links; links to missing or unapproved content show the not-available screen.
- Progress and language choice live in `localStorage`.
- Mobile-first design system: tech blue `#1F4E79`, Africa brown `#8B5A2B`, background `#FAF6EF`, serif headings, full-width cards, one button style; images compressed.
- Existing Luganda UI labels are copied exactly; the build writes or changes no Luganda. The not-available message is the one missing sentence: the placeholder `[LUG: This lesson is not available.]` sits in one constant, is styled as a placeholder, and is rejected by the exporter; the back button reuses `Emabega`.
- Deploy only the built web app; the repo stays private.
- Future features are listed, not built: accounts, personalized paths, quizzes, dashboards, more languages, voice.

**Implementation details derived from those choices**
- Atomic CSV writes; approved-only loader; glossary hints reused from `src/error_tagging.py`.
- The export writes `approved.json` through a temporary file and a swap, like the CSV writes.
- The review page calls `src/review_actions.py`, so approve/unpublish plus export is testable without Streamlit.
- `contentApi` fetches once, validates the shape, and normalises missing fields; `localStorage` keys are versioned.
- Stage 0 screen state stays in Streamlit session state; content and progress stay in files.

**One uncertainty discussed**
- (Stage 0) Streamlit cannot detect scrolling to the end. Clarified: the learner taps **Finish lesson**. Evidence during the build: the button marks done and the empty/duplicate cases behave.
- (Stage 1) How the site data refreshes after an approval. Decided: automatically after Approve or Unpublish, with the live count; a failed export keeps the approval and warns Andy to run the manual command, and tests cover both paths.

**Open issues**
- **Deploy host** — static hosting for `web/dist/` only; chosen at ship time.
- **Image compression** — assumed WebP, roughly under 150 KB each; the exact size is checked during the build.
- Language choice is remembered within a session only in the Stage 0 Streamlit app; the React site remembers it in `localStorage`.
- Module names are drafted by `src/translate_course.py` too; before that Kaggle run, `module_lug_draft` is empty and you type the name yourself, then approve it.
- Base is the default model. Switching to `--model finetuned` depends on the fine-tune results; the review step is unchanged either way.
- Key-term matching is a string check and can miss Luganda word forms; it flags, it never blocks approval.
- Exact interface wording for the review-list empty state ("all caught up") is still a placeholder.
