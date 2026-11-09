---
doc: scope
status: draft
---

<!-- SEEDED by Andy + Claude from decisions Andy already made. Not approved yet.
     The 2-scope skill must read this back, ask the open questions at the bottom, then Andy approves or edits. -->

# [App name: Andy to choose]

A small bilingual course on AI basics. Simple English lessons, a Luganda version drafted by a fine-tuned NLLB model, and a Luganda speaker (Andy) who reviews and approves every lesson before a learner can see it.

## The Unique Kernel
Trust in the Luganda. A machine draft is never shown to a learner. Only text a Luganda speaker approved appears in the learner app. The review page shows the draft next to the English and flags missing key terms, so mistakes like a wrong word for "cat" get caught.

## Who It's For
People who have never used a computer and want to understand AI basics in Luganda.
(Open: how do they reach the app, phone or shared computer? Who sits with them?)

## The Core Loop
1. Andy writes a simple English lesson.
2. NLLB (fine-tuned, on Kaggle) drafts the Luganda.
3. Andy opens the review page, edits the Luganda, checks key terms, clicks Approve.
4. The learner app shows only approved lessons, as modules and lessons, English and Luganda side by side, with a "mark as done" tick.

## Why This Matters
Andy's research project (UCU): can simple Luganda explanations of AI basics reach people with no computer experience? The pilot showed Qwen cannot write Luganda and NLLB can, with word mistakes. So the human check is the product.

## What "Working" Looks Like
In about a minute: open the app, pick a module, read an approved lesson in English and Luganda, tick it done. Then, on the review page: see a draft, fix a word, approve it, and watch it appear in the learner app.

## The POC Boundary
- 8 to 10 lessons in 3 modules
- Review page + learner app (Streamlit)
- Approved-only rule enforced in the learner app
- Base NLLB drafts are fine if fine-tuning is not ready; fine-tuned NLLB is a swap of one setting

## Later
- Approved pairs saved as training data for the next fine-tune
- Audio, more modules, other reviewers, other Ugandan languages

## Explicitly Cut
- Qwen or any other LLM writing Luganda (pilot evidence: it confuses Luganda with Swahili)
- Chatbot look and feel; a generic "AI app"
- More pipeline experiments (A/B/C/T is finished, kept as evidence)
- Any step where the machine or the coding agent approves text

## Open questions for 2-scope to ask Andy (one at a time)
- App name and the feeling it should have (not a generic AI app: what makes it look like it belongs to Luganda learners?)
- Who is the first learner in her mind, and how do they open it?
- Which Luganda speaker besides Andy can review, even once?
