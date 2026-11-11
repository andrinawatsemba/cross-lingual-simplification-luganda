---
doc: scope
status: approved
---

# Soma

A small bilingual course on AI basics: simple English lessons, Luganda versions drafted by fine-tuned NLLB, and a Luganda speaker who approves every lesson before a learner can see it.

> **Reopened 2026-11-11 — Stage 1 learner app moves to React.** The learner app becomes a mobile-first React web app (Vite, plain CSS, minimal dependencies) in `web/`, reading a static `approved.json` exported from the content. The Streamlit learner app stays unchanged until Andy says so; Streamlit remains only for the review page. No backend, database or accounts in Stage 1; progress and language choice live in the browser.

## The Unique Kernel
Trust in the Luganda. A machine draft is never shown to a learner. Only text a Luganda speaker approved appears in the learner app. The review page shows the draft next to the English and flags missing key terms, so a wrong word gets caught before anyone learns it.

## Who It's For
Someone who can read, but is more comfortable reading in Luganda than in English. They have a phone; sometimes they use a shared computer at an NGO. Mostly they learn alone, but sometimes someone sits beside them.

Today they either work through English-first material or have someone explain it. Soma lets them learn AI basics in the language they read best.

## The Core Loop
Andy's side:
1. She writes a simple English lesson.
2. NLLB (fine-tuned, on Kaggle) drafts the Luganda.
3. She opens the review page, reads the draft beside the English, fixes the Luganda, checks the key terms, and clicks Approve.

The learner's side:
1. They open Soma and pick a module.
2. They read the lesson one language at a time, starting in Luganda; one button switches to English and back.
3. They tap Finish lesson at the end, and they come back for the next lesson.

## Inspiration & Identity
The name is Soma. The first screen should feel like a book: academia simplified, easy to understand, with an African context. Calm and readable, not a generic AI app.

## Why This Matters to the Learner
Andy's UCU research asks whether simple Luganda explanations of AI basics can reach people with no computer experience. The pilot showed Qwen cannot write Luganda (it mixes it with Swahili) and NLLB can, with some word mistakes. So the human check is the product, not a nice extra.

## What "Working" Looks Like
In about a minute: open Soma, pick a module, read an approved lesson in Luganda (with a switch to English), finish it, and see it marked done. Then on the review page: see a draft, fix a word, approve it, and watch it appear in the learner app.

The moment that proves it: a draft is not visible to the learner, Andy approves it, and it appears.

## The POC Boundary
- 8 to 10 lessons in 3 modules
- A review page in Streamlit and a learner web app in React + Vite (`web/`)
- The learner app shows only approved versions from `approved.json`, and a test proves the export contains nothing else
- One reviewer for now: Andy
- Base NLLB drafts are fine if fine-tuning is not ready; fine-tuned NLLB is a swap of one setting

Stage 1 boundary:
- Learner site is static: the only data source is `approved.json`; no backend, database or accounts
- The export contains approved fields only — never a draft, working copy or status column — and the zero-approved case stays valid
- `web/public/data/approved.json` is committed to the private repo; it contains approved text only, and a test checks that exact file
- All content access goes through one module (`contentApi`), so a FastAPI + PostgreSQL backend can replace it later without touching the screens
- A lesson is modelled as versions per language, each with a stage (draft, edited, approved); the current Luganda columns keep working
- Progress and language choice live in the browser (`localStorage`)
- Every screen has a hash link (`#/`, `#/course`, `#/modules`, `#/module/<id>`, `#/lesson/<id>`), so static hosting needs no server setup; the phone Back button returns to the previous screen, and a link to a missing or unapproved lesson shows a friendly not-available screen with an `Emabega` back button, never a draft. Its one Luganda sentence is still a visibly bracketed placeholder until Andy writes it, and the export refuses placeholders.
- Approve and Unpublish on the review page update `approved.json` automatically and say how many lessons are live; Save edits never exports, and a manual export command remains as a fallback
- The Streamlit learner app stays unchanged until Andy says so
- Deploy only the built web app; the repo stays private

## Later
- A second Luganda reviewer, who is available but not in the proof of concept
- Approved pairs saved as training data for the next fine-tune
- Accounts and progress across devices
- Personalized learning paths, quizzes and dashboards
- More languages, and voice/audio in Luganda
- Deployment for real learners, beyond the demo

## Explicitly Cut
- Qwen or any other LLM writing Luganda. Pilot evidence: it confuses Luganda with Swahili.
- A chatbot look and feel, or a generic "AI app".
- More pipeline experiments. A/B/C/T is finished and kept as evidence.
- Any step where the machine or the coding agent approves text.
