---
doc: spec
status: approved
---

# Soma — Technical Spec

## How This Works, In Plain Language

Soma is two small Streamlit apps that share two CSV files, like two rooms reading and writing the same notebook.

- The **review page** (`prototype/review.py`) is your desk. It reads the lessons and module names, shows NLLB's draft beside your working copy, and writes your edits and approvals back into the CSVs.
- The **learner app** (`prototype/app.py`) is the classroom. It reads the same CSVs but only ever opens the approved columns. A draft or working copy can never reach it, because the code that loads the learner view never selects those fields.
- **Progress** lives in one small JSON file on the device, `data/progress.json`. No accounts.
- **Pictures** live in `prototype/assets/`. Nothing loads a model: the Luganda drafts come from Kaggle and arrive as CSV values.

This shape is deliberately small. No database, no server, no login, no second data source. The kernel — only approved Luganda is visible — is enforced in one loader function, and one test proves it.

## The Core Journey Through the System

PRD ref: `prd.md > The Core Journey`.

**A learner opens Soma**
1. `prototype/app.py` starts on the welcome screen, reading three image files from `prototype/assets/`.
2. Tapping `tugende tusome` moves to the course home (in-memory screen state).
3. The course button loads `content/modules.csv` through the learner view: modules approved and with an approved Luganda name and at least one approved lesson.
4. Choosing a module loads its approved lessons from `content/course.csv`.
5. Opening a lesson shows `approved_lug` (or `title_lug_approved` for the title). The switch shows `text_en` / `title_en`. It is one or the other, never both.
6. **Finish lesson** writes the lesson id into `data/progress.json`, then returns to the lesson list.
7. Next visit: the lesson list reads `data/progress.json` and marks finished lessons.

**You review a lesson**
1. `prototype/review.py` reads both CSVs and groups lessons by module, drafts first.
2. You open a lesson: English left, Luganda right (`edited_lug` if it exists, else `draft_lug`), key-term strip below.
3. **Save edits** writes the text box into `edited_lug` (or `title_lug_edited`) and leaves everything else untouched.
4. **Approve** copies `edited_lug` into `approved_lug`, copies `title_lug_edited` into `title_lug_approved`, and sets the lesson `status` to `approved`.
5. **Unpublish** sets the lesson `status` back to `draft` and keeps the approved text stored.
6. Editing an approved lesson changes only the working-copy fields; the learner keeps the last approved text, and the list shows `Approved, edited since`.

## Stack

- **Python** (the project's existing environment, `requirements.txt`), **pandas ≥ 2.0** for reading and writing CSV, **Streamlit ≥ 1.30** for both apps, **pytest ≥ 7.0** for tests.
- Docs: [Streamlit](https://docs.streamlit.io/), [pandas](https://pandas.pydata.org/docs/), [pytest](https://docs.pytest.org/).
- Already installed on the laptop; nothing new is needed. No Node, no database, no Docker.
- **Streamlit session state** keeps which screen the learner is on and the current language; it is not used for content or progress.

## Where It Runs and How Someone Tries It

- Runs locally on the Windows laptop in the project's virtual environment. No API keys, no network, no GPU.
- Learner app: `python -m streamlit run prototype/app.py` → open the local URL Streamlit prints.
- Review page: `python -m streamlit run prototype/review.py` → open the local URL Streamlit prints.
- Tests: `python -m pytest -q`.
- The demo is recorded locally. Deployment (Streamlit Community Cloud or Hugging Face Spaces) is optional and comes later in `6-ship`; the repo stays private.

## Look and Feel

Carried forward from `prd.md > Look and Feel` and `scope.md > Inspiration & Identity`:

- **Palette**: tech blue and Africa brown as the two accent colours, on a warm off-white background. Starting values: blue `#1F4E79`, brown `#8B5A2B`, background `#FAF6EF`.
- **Book feel**: serif headings, generous spacing, large simple body text (about 18–20 px) for a beginner reading on a phone. Calm, not busy.
- **Pictures**: your logo from the attached image, a generated African teacher illustration on the welcome screen with a gentle wave/bob animation, and a generated AI-brain illustration on the course home.
- **Interface copy**: short, plain, in the chosen language. Your Luganda strings are used exactly as supplied: `yiga mululimi lwo`, `tugende tusome`, `Okumanya Manyi`, `emisomo`, `Artificial Intelligence (amagezi agakolebwa Kompyuta)`. Any new Luganda label is a placeholder like `[LUG: ...]` until you supply it.
- Streamlit styling is applied through a small CSS block in `prototype/ui.py`; it can style buttons, colours, spacing and type, but it is not a free-form layout engine. The layout stays Streamlit's column model.

## Components

### Shared content store — `src/course_store.py`
Reads and writes `content/modules.csv` and `content/course.csv`.
- `load_modules()` / `load_lessons()` — read with all columns as text, check the expected headers, and raise a clear error if a file or column is missing.
- `learner_modules()` / `learner_lessons(module_id)` — return only approved rows and only the approved fields. This is the kernel; the learner app calls nothing else for content.
- `review_rows()` — the full rows for the review page, grouped by module with drafts first.
- `save_lesson_edit()` / `save_module_edit()` — write the working-copy fields only.
- `approve_lesson()` / `approve_module()` — copy working copies into approved fields, set status, set `reviewed_at`.
- `unpublish_lesson()` — set status `draft`, keep the approved text.
- `reset_lesson_to_draft()` / `reset_module_to_draft()` — reload the NLLB draft into the editor.
- Every write goes to a temporary file and is then swapped into place, so a crash cannot leave a half-written CSV.

PRD ref: `prd.md > Review page`, `prd.md > Learner app`.

### Progress store — `src/progress.py`
- `load()` / `save()` / `clear()` for `data/progress.json`.
- Shape: `{"completed": ["m1_l1", "m1_l2"], "last_module": "m1"}`.
- A missing or unreadable file is treated as empty progress, never an error screen.
- Start fresh deletes the file after a confirmation.

PRD ref: `prd.md > Completion and resume`.

### Learner app — `prototype/app.py`
One Streamlit file with five screen functions: welcome, course home, modules, lesson list, lesson. Screen state and the chosen language live in `st.session_state` (Luganda is the default each session).
- Welcome: images, your strings, `tugende tusome`.
- Course home: tagline, `Okumanya Manyi`, `emisomo`, brain image, course button.
- Modules: `learner_modules()` as buttons, in `module_order`.
- Lesson list: titles in the chosen language, tick for completed, done/total progress; starting a lesson sets `last_module`.
- Lesson: one language at a time with a single switch button, text in the chosen language, **Finish lesson** at the bottom.
- Empty state: when no module or lesson is visible, the "lessons are being prepared" screen.
- Start fresh in the sidebar with a confirmation.

PRD ref: `prd.md > Learner app`, `prd.md > Empty states`.

### Review page — `prototype/review.py`
One Streamlit file. The list groups lessons by module and sorts drafts first. Each module group has a small module-name editor above its lessons (English, working copy, Save, Approve). Each lesson row opens the review view.
- Comparison: English left, Luganda right (working copy if present, else draft).
- Key-term strip: for every glossary term in the English text, mark present or missing in the current Luganda text; missing terms are flagged. Reuses `src/error_tagging.py`'s glossary loader and normaliser. Hints only — nothing is auto-corrected or auto-approved.
- Buttons: Save edits, Reset to NLLB draft, Approve, Unpublish.
- Status tags: Draft, Approved, `Approved, edited since` (working copy differs from the approved field).

PRD ref: `prd.md > Review page`.

### Styling and assets — `prototype/ui.py`, `prototype/assets/`
- `ui.py` holds the palette, CSS, the language switch helper, and the header/empty-state renderers.
- `assets/logo.png` — converted from your attached image; `assets/teacher.png` — generated teacher illustration, animated by CSS; `assets/ai_brain.png` — generated brain illustration.
- Image generation is a one-time build step; the apps only load the files.

PRD ref: `prd.md > Look and Feel`.

### Tests — `tests/test_learner_visibility.py`, `tests/test_review_flow.py`, `tests/test_progress.py`
- Learner visibility: with a temporary pair of CSVs containing a draft lesson, an edited-but-approved lesson, and an approved lesson, the learner view returns only the approved lesson, and no draft or working-copy text appears anywhere.
- Hidden module: a module without an approved name or without approved lessons never appears.
- Review flow: save edits leaves approved untouched; approve copies working copy; unpublish hides the lesson; reset restores the NLLB draft.
- Progress: finish, reload, and start fresh behave as described.
- Key terms: a missing glossary term is flagged; a present one is not.
- Tests build their own temporary files and never write to `content/`.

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

### Visibility rules
- A module is visible when `status` is `approved`, `module_lug_approved` is not empty, and at least one of its lessons is visible.
- A lesson is visible when its `status` is `approved` and `approved_lug` is not empty.
- The learner app reads only `approved_lug`, `title_lug_approved`, `module_lug_approved`, `title_en`, `text_en`, `module_en`, and `key_terms`. It never reads `draft_lug`, `edited_lug`, any `*_draft`, or any `*_edited`.
- The review page never writes `draft_lug`, `title_lug_draft`, or `module_lug_draft`.

### `data/progress.json` — device progress
- `completed`: list of finished lesson ids.
- `last_module`: the module whose lesson list the learner returns to.
- Lives on the device, is gitignored, and is cleared by Start fresh.

### When someone leaves and comes back
- Content changes are saved to CSV immediately; both apps re-read on each interaction.
- Progress survives closing the app; screen position does not (they return to the lesson list).

## File Structure

```
cross-lingual-simplification-luganda/
├── content/
│   ├── modules.csv            # module names, three Luganda stages
│   └── course.csv             # lessons, three Luganda stages
├── data/
│   └── progress.json          # device progress (gitignored)
├── prototype/
│   ├── app.py                 # learner app (welcome ... lesson)
│   ├── review.py              # review page
│   ├── ui.py                  # palette, CSS, shared screen helpers
│   └── assets/
│       ├── logo.png
│       ├── teacher.png
│       └── ai_brain.png
├── src/
│   ├── course_store.py        # CSV read/write + approved-only view
│   ├── progress.py            # progress.json read/write/clear
│   └── error_tagging.py       # existing glossary helpers (reused)
├── tests/
│   ├── test_learner_visibility.py
│   ├── test_review_flow.py
│   └── test_progress.py
└── devpost/                   # planning docs
```

## External Services and Dependencies

- No APIs, keys, accounts, databases, or hosting in the PoC.
- Dependencies are the existing `requirements.txt`: pandas, Streamlit, pytest. Docs linked under **Stack**.
- Image generation happens once during the build, not when the app runs.

## Important Failure Modes

- **A CSV is missing or a column is renamed** → the learner app shows the friendly "lessons are being prepared" screen; the review page shows a plain error naming the missing file or column. No traceback on screen.
- **A save fails or the app closes mid-write** → the temporary-file swap means the old CSV stays intact; the review page shows a message and the status does not change.
- **`progress.json` is missing or corrupt** → treated as no progress; the learner can Start fresh.
- **No approved content yet** → the empty state, never a draft.

## What Was Simplified and Why

- **Two CSV files** instead of a database — one reviewer, one writer; a database adds setup with no benefit for 8–10 lessons.
- **Local JSON progress** instead of accounts — proves continuation and shared-device reset without auth, which the PoC does not need.
- **A Finish lesson button** instead of scroll detection — Streamlit cannot reliably detect reaching the end; the button is honest and testable. Tradeoff: one tap where the PRD first imagined none.
- **Generated still images with a CSS wave** instead of a true GIF — a hand-coded animation would look crude and add size for no product gain.
- **Drafts imported from Kaggle** instead of running NLLB in the app — keeps the app light and model-free.
- **No quizzes** — deferred in the PRD; they would multiply the Luganda review work.

## Decisions and Open Issues

**Learner choices**
- One `content/modules.csv` and one `content/course.csv`, with three Luganda stages for lesson text, lesson titles and module names — so no machine title can reach a learner without approval.
- Module names are approved once, on the module's own row and editor, not repeated per lesson.
- Progress on the device in `data/progress.json`, with Start fresh.
- Finish lesson button for completion.
- Generated images for the teacher and AI brain; logo converted from the attached file.
- New `content/`, `prototype/assets/` and the two new test files.

**Implementation details derived from those choices**
- Atomic CSV writes; approved-only loader; glossary hints reused from `src/error_tagging.py`.
- Screen state in Streamlit session state; content and progress always in files.

**One uncertainty discussed**
- Streamlit cannot detect scrolling to the end. Clarified: the learner taps **Finish lesson**. Evidence during the build: the button marks done and the empty/duplicate cases behave.

**Open issues**
- Language choice is remembered within a session only; a new session starts in Luganda. Can change later.
- Module names need NLLB drafts too; if Kaggle has none, `module_lug_draft` is empty and you type the name yourself, then approve it.
- Key-term matching is a string check and can miss Luganda word forms; it flags, it never blocks approval.
- Exact interface wording for the review-list empty state ("all caught up") is still a placeholder.
