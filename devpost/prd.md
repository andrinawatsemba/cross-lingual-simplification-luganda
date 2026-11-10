---
doc: prd
status: approved
---

# Soma — Product Requirements

A bilingual AI-basics course for people who read more comfortably in Luganda than in English: simple English lessons, Luganda drafts from fine-tuned NLLB, and one human approver who decides what a learner may see.
Source: `scope.md > Who It's For`, `The Core Loop`, `The Unique Kernel`.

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
5. When she is happy she clicks **Approve**. Her working text is copied into the approved field and the status becomes approved. Only then does the lesson appear in the learner app.
6. If she edits an approved lesson later, learners keep seeing the last approved text while she works. The lesson shows an `Approved, edited since` tag, and clicking Approve again replaces the approved text with her working copy.
7. **Unpublish** takes an approved lesson down immediately, for a serious mistake.

## Screens and Layout

### Learner app
- **Welcome** — SOMA name, logo, tagline `yiga mululimi lwo`, welcoming teacher graphic, `tugende tusome` button.
- **Course home** — tagline `knowledge is power` with `Okumanya Manyi` in brackets, `emisomo`, AI-brain visual, course button `Artificial Intelligence (amagezi agakolebwa Kompyuta)`.
- **Modules** — the three built modules, in order, each a button.
- **Lesson list** — for the chosen module: lesson titles, done state, and progress through the module.
- **Lesson** — one language at a time, with one switch button. Luganda opens first. The whole app follows the switch: titles and lessons are in the chosen language.

### Review page
- **Review list** — every lesson grouped by module, with a status tag; drafts first.
- **Review lesson** — English left, Luganda right; key-term strip below; Luganda text box; Save edits, Reset to NLLB draft, Approve, Unpublish.

The review page is a separate surface from the learner app; a learner never reaches it.

## Look and Feel

A book, not a generic AI app: academia simplified, easy to understand, with an African context. The colours are tech blue and Africa brown. The logo comes from Andy's attached image. The welcome screen uses a welcoming African teacher graphic (gif); the course home uses an AI-brain visual. Calm and readable throughout.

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

## What We're Building

- The learner app: welcome, course home, modules, lesson list, lesson reading with language switch, Finish lesson completion, device progress, Start fresh, approved-only rule.
- The review page: grouped list with status tags, English/Luganda comparison, key-term flags, working copy, Save edits, Reset to NLLB draft, Approve, Unpublish.
- The approved-only rule, proven by a test.
- The visual identity: book feel, tech blue and Africa brown, logo, teacher graphic, AI-brain visual, and Andy's supplied Luganda strings.

## Deferred From the POC

- **Mini assessments and module assessments** — quizzes are real product work, and every question needs Andy's Luganda review. Later.
- **The full 7 modules (about 35–40 lessons)** — the proof of concept builds 3 modules and 8–10 lessons.
- **Other courses** — the course home has one course for now; more courses are later.
- **Accounts and progress across devices** — progress stays on one device, with Start fresh.
- **Audio** — later.
- **Second reviewer** — only Andy in the proof of concept.

## Possible Later Enhancements

- Quizzes at the end of lessons and after each module, with Andy approving every question.
- The remaining modules and lessons of the full course.
- More courses beyond AI basics.
- Accounts so a learner keeps progress on any device.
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
