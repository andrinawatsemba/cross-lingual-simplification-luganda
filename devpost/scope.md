---
doc: scope
status: approved
---

# Soma

A small bilingual course on AI basics: simple English lessons, Luganda versions drafted by fine-tuned NLLB, and a Luganda speaker who approves every lesson before a learner can see it.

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
- A review page and a learner app, both Streamlit
- The learner app shows only rows with status=approved, and a test proves it
- One reviewer for now: Andy
- Base NLLB drafts are fine if fine-tuning is not ready; fine-tuned NLLB is a swap of one setting

## Later
- A second Luganda reviewer, who is available but not in the proof of concept
- Approved pairs saved as training data for the next fine-tune
- Audio, more modules, other Ugandan languages, deployment for real learners

## Explicitly Cut
- Qwen or any other LLM writing Luganda. Pilot evidence: it confuses Luganda with Swahili.
- A chatbot look and feel, or a generic "AI app".
- More pipeline experiments. A/B/C/T is finished and kept as evidence.
- Any step where the machine or the coding agent approves text.
