---
doc: prd
status: approved
---

# Soma — Product Requirements

A bilingual AI-basics course for people who read more comfortably in Luganda than in English: simple English lessons, Luganda drafts from fine-tuned NLLB, and one human approver who decides what a learner may see.
Source: `scope.md > Who It's For`, `The Core Loop`, `The Unique Kernel`.

> **Reopened 2026-11-11 — Stage 1 learner app moves to React.** The learner screens and their behaviour stay as described here. They are now built as a mobile-first React web app in `web/`, reading a static `approved.json` that contains approved versions only. Streamlit remains only for the review page; the current Streamlit learner app stays unchanged until Andy says so. No backend, database or accounts in Stage 1; progress and language choice live in the browser.

## The Core Journey

### The learner's path
1. They open Soma and see the welcome screen: the name SOMA, the logo, the tagline `yiga mululimi lwo`, a welcoming African teacher graphic, and a button reading `tugende tusome`.
2. They tap the button and reach the course home: the tagline `knowledge is power` with `Okumanya Manyi` in brackets, the word `emisomo`, an AI-brain visual, and one course button reading `Artificial Intelligence (amagezi agakolebwa Kompyuta)`.
3. They tap the course and see the three built modules, listed first to last.
4. They choose a module and see its lessons: each lesson title, which lessons are done, and how far through the module they are.
5. They open a lesson. It opens in Luganda. One button switches to English and the same button switches back; their position in the lesson is kept.
6. At the end of the lesson they tap **Finish lesson**; it is marked done and their progress is saved on that device.
7. When they come back, they land on the lesson list with their progress shown, not inside the lesson.

### Andy's path (review)
1. Fine-tuned NLLB writes the Luganda drafts on Kaggle, and the drafts arrive in the course data.
2. Andy opens the review page: all lessons grouped by module, each with a status tag (Draft or Approved). Drafts sit at the top so she knows what is left.
3. She clicks a lesson. The page shows the English on the left and the Luganda on the right, side by side. Under them is a strip of key terms from the glossary, each marked as present or missing in the Luganda text; missing terms are flagged so she knows where to look.
4. The Luganda text box opens with her saved working copy if one exists, otherwise with the NLLB draft. She edits the text and clicks **Save edits** as often as she likes. Saving keeps her work but publishes nothing.
5. When she is happy she clicks **Approve**. Her working text is copied into the approved field and the status becomes approved. The site data updates immediately, a message reports how many lessons are live, and only then does the lesson appear in the learner app.
6. If she edits an approved lesson later, learners keep seeing the last approved text while she works. The lesson shows an `Approved, edited since` tag, and clicking Approve again replaces the approved text with her working copy.
7. **Unpublish** takes an approved lesson down immediately, updates the site data, and reports the new live count, for a serious mistake.

## Screens and Layout

### Learner app
The same five screens in Stage 1, rendered by the React web app. The journey below is unchanged.
- **Welcome** — SOMA name, logo, tagline `yiga mululimi lwo`, welcoming teacher graphic, `tugende tusome` button.
- **Course home** — tagline `knowledge is power` with `Okumanya Manyi` in brackets, `emisomo`, AI-brain visual, course button `Artificial Intelligence (amagezi agakolebwa Kompyuta)`.
- **Modules** — the three built modules, in order, each a button.
- **Lesson list** — for the chosen module: lesson titles, done state, and progress through the module.
- **Lesson** — one language at a time, with one switch button. Luganda opens first. The whole app follows the switch: titles and lessons are in the chosen language.
- **Not available** — reached only by a link to a lesson or module that is missing or not approved. A friendly card, never a draft, with a back button labelled `Emabega` and a way back to the course. In English it says "This lesson is not available." In Luganda it shows the placeholder `[LUG: This lesson is not available.]` until Andy supplies her sentence; the placeholder is visibly marked and is never treated as lesson content.

Each screen has its own hash link: `#/` (welcome), `#/course`, `#/modules`, `#/module/<moduleId>`, `#/lesson/<lessonId>`. The phone Back button returns to the previous screen in the app, not out of it.

### Review page
- **Review list** — every lesson grouped by module, with a status tag; drafts first.
- **Review lesson** — English left, Luganda right; key-term strip below; Luganda text box; Save edits, Reset to NLLB draft, Approve, Unpublish.

The review page is a separate surface from the learner app; a learner never reaches it.

## Look and Feel

A book, not a generic AI app: academia simplified, easy to understand, with an African context. Calm and readable throughout.

- **Mobile-first**: one column, designed first for a phone; full-width cards; one button style in the whole app.
- **Palette**: tech blue `#1F4E79` and Africa brown `#8B5A2B` on a warm background `#FAF6EF`.
- **Type**: serif headings, large simple body text for a beginner, generous spacing.
- **Pictures**: your logo from the attached image, a welcoming African teacher graphic on the welcome screen, and an AI-brain visual on the course home. The logo and pictures are compressed for the web, keeping the same images.
- **Interface copy**: every Luganda label is copied exactly from the current learner app — `yiga mululimi lwo`, `tugende tusome`, `Okumanya Manyi`, `emisomo`, `Artificial Intelligence (amagezi agakolebwa Kompyuta)`, `Emabega`, `Maliriza essomo`, `Tandika obuggya`, `Sazaamu`, `Yee, tandika buggya`, `Amasomo gategekebwa`, `Kino kijja okusiimuula by’otuseeko ku kyuma kino.` No Luganda is written or changed by the build. One new Luganda sentence is still missing: the not-available message. Its placeholder is `[LUG: This lesson is not available.]`, kept visibly bracketed so it cannot be read as real content, and Andy will supply the sentence.

## Features and Behavior

### Learner app

- **Welcome screen** — shows the name, logo, tagline, teacher graphic, and the `tugende tusome` button.
  - [ ] A learner new to the app sees exactly these elements, with no draft text anywhere.
  - [ ] Tapping the button goes to the course home.

- **Course home** — shows the tagline, `Okumanya Manyi`, `emisomo`, the AI-brain visual, and the Artificial Intelligence course button.
  - [ ] The screen does not list other courses in the proof of concept.

- **Modules** — only the three built modules appear, first to last.
  - [ ] A module with no approved lessons is not shown in the learner app.
  - [ ] The four later modules of the full course are not shown; the bigger plan lives in the demo and README instead.

- **Lesson list** — for one module, shows its lessons.
  - [ ] Each lesson shows its title, whether it is done, and the learner's progress through the module.
  - [ ] Titles follow the language switch.
  - [ ] A module with only some lessons approved shows only the approved ones.

- **Lesson reading** — one language at a time.
  - [ ] A lesson opens in Luganda.
  - [ ] One button switches to English and back to Luganda.
  - [ ] Switching keeps the learner's position in the lesson; they do not have to scroll past a second language.
  - [ ] The learner never sees a draft or unapproved Luganda.

- **Completion and resume** — progress lives on the device.
  - [ ] Tapping **Finish lesson** at the end marks the lesson done.
  - [ ] Returning later lands on the lesson list with progress shown, and lessons can be continued from there.
  - [ ] **Start fresh** clears progress on that device, after a confirmation.

- **Empty states** — before any lesson is approved, the AI course shows a friendly "lessons are being prepared" screen.
  - [ ] No empty page, no error, and no machine draft.

- **Links and Back** — every screen is addressable.
  - [ ] Opening a link to an approved lesson shows that lesson, in the chosen language.
  - [ ] Opening a link to a lesson that is missing or not approved shows the friendly not-available screen, never a draft.
  - [ ] The phone Back button returns to the previous screen in the app.
  - [ ] A link opened directly still has an in-app previous screen, so Back does not leave the app.
  - [ ] The not-available screen has a back button using the existing `Emabega` label on the Luganda side, and course/Back wording on the English side.
  - [ ] The placeholder `[LUG: This lesson is not available.]` is shown in a distinct placeholder style, never as lesson text, and the exported site data can never contain it.

### Review page

- **Review list** — lessons grouped by module with status tags.
  - [ ] Drafts are listed before approved lessons.
  - [ ] Each lesson shows Draft, Approved, or `Approved, edited since`.
  - [ ] The list can be read at a glance to see what is left to review.

- **Review lesson** — comparison and editing.
  - [ ] English is on the left, Luganda on the right.
  - [ ] The key-term strip marks each glossary term present or missing in the Luganda, and flags the missing ones.
  - [ ] The text box opens with the saved working copy, or the NLLB draft if no working copy exists.
  - [ ] **Save edits** stores the working copy without publishing.
  - [ ] **Reset to NLLB draft** brings the original machine text back into the box.
  - [ ] The NLLB draft is never overwritten.

- **Approving and unpublishing**.
  - [ ] **Approve** copies the working text into the approved field and sets the status to approved.
  - [ ] Approving updates the learner site's data immediately and shows a message such as `Site data updated: 6 lessons live.`
  - [ ] **Unpublish** updates the site data the same way, with the new live count.
  - [ ] **Save edits** never updates the site data; only Approve and Unpublish do.
  - [ ] If the site update fails, the approval stays saved, a clear warning appears, and it tells Andy to run the manual export command.
  - [ ] Only Andy's Approve action can approve a lesson; nothing automatic does.
  - [ ] The learner app reads only the approved field.
  - [ ] Editing an approved lesson leaves the approved text live and shows `Approved, edited since`.
  - [ ] Approving again replaces the approved text with the working copy.
  - [ ] **Unpublish** hides the lesson from learners immediately.

## States and Boundaries

- **First use** — the welcome screen, before any progress exists.
- **Nothing approved yet** — the learner sees "lessons are being prepared" inside the AI course.
- **Module with no approved lessons** — hidden from the learner.
- **Partially approved module** — only the approved lessons appear.
- **Approved lesson being re-edited** — learners keep the last approved version; the review list shows `Approved, edited since`.
- **Unpublished lesson** — disappears from the learner app immediately.
- **Progress** — stored per device; another person on the same device sees the same progress unless Start fresh is used.
- **Direct link to a missing or unapproved lesson or module** — the friendly not-available screen; never a draft and never a blank page.
- **Direct link opened fresh** — the app seeds an in-app previous screen, so Back does not immediately leave Soma.
- **Review list with nothing to review** — shows a calm "all caught up" message. *(Assumption.)*
- **Drafts** — never visible anywhere in the learner app.

## Product Decisions

- **Luganda first, one language at a time** — the learner reads Luganda without scrolling past English; the switch is one button, and the whole app follows it.
- **English beside the Luganda on the review page** — Andy needs both to compare and catch mistakes.
- **A separate working copy, NLLB draft untouched** — Andy can always see what the machine wrote; the draft stays available for reference and later fine-tuning.
- **Approved text stays live while Andy edits** — learners are not cut off mid-review; the `Approved, edited since` tag shows pending changes.
- **Unpublish exists** — a serious mistake can be taken down immediately.
- **Only the three built modules appear** — empty "coming soon" cards were rejected; the full seven-module plan goes in the demo and README.
- **Progress is per device with Start fresh** — no accounts in the proof of concept, and a shared phone or NGO computer can be reset for the next learner.
- **Resume lands on the lesson list, not mid-lesson** — the learner sees where they are before continuing.
- **8–10 lessons in three modules now; the seven-module course is the full product** — the proof of concept proves the kernel, not the whole curriculum.

Stage 1 platform decisions:
- **Static learner site** — it reads one exported `approved.json`; no backend, database or accounts yet.
- **Approved versions only in the export** — no draft, working copy or status column ever leaves the CSVs for the site; a test proves it, including when nothing is approved.
- **One data doorway** — all content access goes through one module so a FastAPI + PostgreSQL backend can be added later without changing the screens.
- **Multilingual from the start** — a lesson has versions per language, each with a stage (draft, edited, approved); the current Luganda columns keep working.
- **Progress and language choice in the browser** — stored locally on the device, as before.
- **Approve and Unpublish update the site data automatically** — the review page exports right after the approval is saved and reports how many lessons are live; Save edits never exports; the manual export command stays as a fallback.
- **Hash links for every screen** — `#/lesson/<id>` and friends work on any static host with no server setup; Back follows the phone's history, and a link to unapproved content shows the not-available screen.
- **The not-available Luganda is a bracketed placeholder until Andy writes it** — `[LUG: This lesson is not available.]`, visually marked, defined once, and blocked from the exported site data by a test, so it can never pass for real content. The back button reuses `Emabega`.
- **The exported file is committed** — `web/public/data/approved.json` lives in the private repo; it holds approved text only, which is exactly what learners are meant to see, and a test checks that exact file.
- **The Streamlit learner app stays unchanged** until Andy says so; Streamlit remains only for the review page.

## What We're Building

- The learner app as a mobile-first React site in `web/`: welcome, course home, modules, lesson list, lesson reading with language switch, Finish lesson completion, browser progress, Start fresh, approved-only data.
- `src/export_approved.py`: one command that turns the CSVs into `approved.json`, approved versions only.
- `contentApi`: the single module the screens use for content, progress and language, so a backend can replace it later.
- The approved-only rule, proven by a test that covers the export and the zero-approved case.
- The review page in Streamlit: grouped list with status tags, English/Luganda comparison, key-term flags, working copy, Save edits, Reset to NLLB draft, Approve, Unpublish.
- The visual identity: book feel, tech blue and Africa brown, mobile-first layout, compressed logo and pictures, and Andy's supplied Luganda strings copied exactly.

## Deferred From the POC

- **Accounts and progress across devices** — Stage 1 keeps progress in the browser.
- **A backend and database** — the content API is one module now so FastAPI + PostgreSQL can come in later.
- **Personalized learning paths** — every learner follows the same modules in Stage 1.
- **Dashboards** — for Andy or a teacher; not in Stage 1.
- **Mini assessments and module assessments** — quizzes are real product work, and every question needs Andy's Luganda review. Later.
- **The full 7 modules (about 35–40 lessons)** — the proof of concept builds 3 modules and 8–10 lessons.
- **Other courses** — the course home has one course for now; more courses are later.
- **More languages and voice** — later.
- **Audio** — later.
- **Second reviewer** — only Andy in the proof of concept.

## Possible Later Enhancements

- Accounts so a learner keeps progress on any device.
- Personalized learning paths.
- Quizzes at the end of lessons and after each module, with Andy approving every question.
- Dashboards for Andy or a teacher.
- More languages, and voice in Luganda.
- The remaining modules and lessons of the full course.
- More courses beyond AI basics.
- Audio narration in Luganda.
- Approved pairs saved as training data for the next fine-tune.

## Non-Goals

- No machine or agent approval, ever — only Andy's Approve action.
- No machine draft shown to a learner, in any form.
- No chatbot or generic AI-app look.
- No Qwen or any LLM writing Luganda (pilot evidence: it confuses Luganda with Swahili).
- No more pipeline experiments; A/B/C/T is finished and kept as evidence.
- No multiple reviewers, quizzes, or extra courses in this proof of concept.

## Open Questions

- **New data fields** — the working copy, Luganda lesson titles, and Luganda module names go beyond the current `course.csv` columns. `4-spec` must settle the schema. Does not block this PRD.
- **Start fresh placement** — assumed as a button on the course home with a confirmation. Minor; confirm during the build.
- **Review-list empty message** — assumed "all caught up". Minor; wording can be settled at build time.
- **Reading text style** — assumed large, simple, book-like text for beginners. `4-spec` turns the Look and Feel into concrete styling.
- **Key-term matching** — how glossary terms are matched against Luganda word forms is a `4-spec`/data question.

Stage 1 questions (before any build):
- **Deploy host** — static hosting for the built `web/` site only; chosen at ship time. The repo stays private.
- **Image compression** — assumed WebP, roughly under 150 KB per image.
