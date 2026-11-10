---
doc: checklist
status: approved
---

# Build Checklist

Build mode: learn

## Slices

- [x] **1. Approved lessons appear; drafts never do**
  Becomes usable: `content/modules.csv` and `content/course.csv` exist with their headers, and a running learner page lists only approved lessons — or the friendly "lessons are being prepared" screen when nothing is approved.
  Why now: The kernel is the product. Proving it on the first slice, with a test, means every later screen is built on a rule that already holds.
  PRD ref: `prd.md > Features and Behavior > Learner app` (Lesson list); `prd.md > States and Boundaries` (Nothing approved yet, Drafts)
  Spec ref: `spec.md > Components` (Shared content store), `spec.md > Data Model` (Visibility rules), `spec.md > File Structure`
  Build: Create the two content CSVs with headers only. Add `src/course_store.py` with `load_modules`, `load_lessons`, `learner_modules`, `learner_lessons`, approved-only field selection, and a clear error for missing files or columns. Replace the pilot `prototype/app.py` with the minimal learner page (module buttons, approved lesson titles, empty state). Add `tests/test_learner_visibility.py` using temporary CSVs: a draft, a working copy that is not approved, and an approved lesson.
  Verify (mechanical): `python -m pytest -q tests/test_learner_visibility.py` passes; a small python check confirms the learner loader returns no draft or working-copy text.
  Learner check: Open the learner app and confirm it shows the "lessons are being prepared" message, not a draft or an error.
  Commit: `Add approved-only content store and hidden-draft test`

- [x] **2. You can review a draft, save your text, and approve it**
  Becomes usable: The review page lists lessons grouped by module with status tags, opens one with English left and Luganda right, saves your working copy, and approves it — after which the lesson appears in the learner app.
  Why now: This is the other half of the kernel and the moment that proves the product: a draft that was invisible becomes visible only after your Approve.
  PRD ref: `prd.md > The Core Journey` (Andy's path 2–5); `prd.md > Features and Behavior > Review page`
  Spec ref: `spec.md > Components` (Review page), `spec.md > Data Model` (working copy and approved fields)
  Build: Add the write side of `src/course_store.py` — `review_rows`, `save_lesson_edit`, `approve_lesson`, `save_module_edit`, `approve_module` — with atomic CSV writes and `reviewed_at`, plus the module-name editor above each group. Add `prototype/review.py` with the grouped list (drafts first), the comparison view, a text box that opens on the working copy or the draft, Save edits and Approve. Add `tests/test_review_flow.py` proving save leaves the approved field untouched and approve copies the working copy.
  Verify (mechanical): `python -m pytest -q tests/test_review_flow.py` passes; a python check on a temporary CSV shows the learner view gaining the lesson only after `approve_lesson`.
  Learner check: Put one test lesson in `content/course.csv` (your English, your Luganda as the draft). Open the review page, fix a word, Save, Approve, then open the learner app and confirm the lesson now appears. Tell me if the side-by-side is easy to read.
  Commit: `Add review page and approval flow`

- [ ] **3. The review page has its safety rails**
  Becomes usable: Module names get the same edit-and-approve treatment, key terms are flagged when missing, Reset brings the NLLB draft back, Unpublish hides a lesson immediately, and re-editing an approved lesson shows `Approved, edited since` without changing what learners see.
  Why now: These behaviours protect the kernel once real lessons flow through it; they are cheaper to add while the review page is fresh.
  PRD ref: `prd.md > Features and Behavior > Review page` (key-term strip, Reset, edited since); `prd.md > States and Boundaries` (Approved lesson being re-edited, Unpublished lesson)
  Spec ref: `spec.md > Components` (Review page), `spec.md > Data Model` (Visibility rules)
  Build: Add `unpublish_lesson`, `reset_lesson_to_draft`, `reset_module_to_draft`. Add the key-term strip using `src/error_tagging.py`, the status tag `Approved, edited since`, and Unpublish and Reset buttons. Extend `tests/test_review_flow.py`.
  Verify (mechanical): `python -m pytest -q tests/test_review_flow.py` passes for unpublish, reset, module approval and the edited-since flag; a python check confirms an unpublished lesson leaves the learner view.
  Learner check: Open an approved lesson, change a word without approving, and confirm the learner app still shows the old text while the review list says `Approved, edited since`. Then try Unpublish and Reset.
  Commit: `Add review safety rails and key-term hints`

- [ ] **4. The welcome and course screens look like Soma**
  Becomes usable: The welcome screen shows SOMA, the logo, `yiga mululimi lwo`, the teacher illustration and `tugende tusome`; the course home shows `knowledge is power` with `Okumanya Manyi`, `emisomo`, the AI-brain image and the course button — in the book-like blue and brown styling.
  Why now: The app already works; this slice gives the journey its identity before the later screens are styled on top of it.
  PRD ref: `prd.md > Screens and Layout` (Welcome, Course home); `prd.md > Look and Feel`
  Spec ref: `spec.md > Look and Feel`, `spec.md > Components` (Styling and assets)
  Build: Add `prototype/ui.py` (palette, CSS, header and empty-state helpers). Convert the attached logo to `prototype/assets/logo.png`; generate `teacher.png` and `ai_brain.png`; add the gentle CSS wave. Build the welcome and course-home screens in `prototype/app.py` with your strings unchanged. New Luganda labels stay as `[LUG: ...]` placeholders.
  Verify (mechanical): `python -m pytest -q` still passes; a python check opens the three images and reports their sizes, and confirms all files stay under 5 MB.
  Learner check: Run the learner app and look at the welcome and course screens. Tell me what feels right or wrong about the colours, the pictures and the wording.
  Commit: `Add Soma welcome and course home screens`

- [ ] **5. You can choose a module and see your lessons and progress**
  Becomes usable: The three built modules appear in order as buttons; choosing one shows its approved lessons with titles in the chosen language, what is done, and how far through the module the learner is.
  Why now: The learner can now see the course's shape and where they are, before opening a lesson.
  PRD ref: `prd.md > Features and Behavior > Learner app` (Modules, Lesson list); `prd.md > Screens and Layout` (Modules, Lesson list)
  Spec ref: `spec.md > Components` (Learner app), `spec.md > Data Model` (`data/progress.json`)
  Build: Add `src/progress.py` with `load` and the empty-by-default shape. Add the modules screen (approved modules only, in `module_order`) and the lesson list with done ticks and done/total. Add the one-button language switch for titles, Luganda default, and apply it to module and lesson titles.
  Verify (mechanical): `python -m pytest -q` passes, including progress-load tests in `tests/test_progress.py`; a python check confirms a module without an approved name or without approved lessons is absent.
  Learner check: Open the app, switch the module and lesson titles to English and back, and confirm the three modules and their lessons read correctly in both languages.
  Commit: `Add modules, lesson list and language switch`

- [ ] **6. A learner can read, finish and come back**
  Becomes usable: A lesson opens in Luganda, one button switches to English and back, Finish lesson marks it done and saves progress on the device, the learner returns to the lesson list, and Start fresh clears progress after a confirmation.
  Why now: This closes the core journey; every earlier slice is now reachable through the screens a learner actually uses.
  PRD ref: `prd.md > The Core Journey` (learner's path 5–7); `prd.md > Features and Behavior > Learner app` (Lesson reading, Completion and resume)
  Spec ref: `spec.md > Components` (Learner app, Progress store), `spec.md > Important Failure Modes`
  Build: Add the lesson screen with the Luganda/English switch and Finish lesson at the end. Add `save` and `clear` to `src/progress.py`, the done tick on return, resume to the lesson list, and Start fresh in the sidebar behind a confirmation. Treat a missing or corrupt `progress.json` as empty. Extend the progress tests.
  Verify (mechanical): `python -m pytest -q` passes; a python check finishes a lesson, reloads progress, and clears it.
  Learner check: Open a lesson, switch languages, tap Finish lesson, go back and see it ticked; close and reopen the app to see progress kept; then use Start fresh and confirm it resets.
  Commit: `Add lesson reading, Finish lesson and Start fresh`

## Hands-on Checkpoints

- [ ] Early usable behavior explored — after slice 3 (review and approve loop)
- [ ] Final kick-the-tires exploration and feedback completed

## Final Review

- [ ] Final review complete — feedback resolved and learner confirms ready to ship

## Code Tour and App Map

- [ ] Learning activity complete — guided route, focused alternative, prior practice connected, or brief recap
- [ ] Optional edit and transfer reflection addressed — offered/declined/already covered/not applicable as appropriate
- [ ] `devpost/app-map.html` generated from finished code, checked, and shown, including a project-grounded practice to reuse

Activity and evidence: [not started]
Route and stops: [not started]
Edit outcome: [not started]
Reflection: [not started]
Activity mode: [not started]

## Revisions

- Module-name approval moved from slice 3 to slice 2 — the learner app hides a module until its Luganda name is approved, so the approve-to-visible loop could not be seen end to end without it.
