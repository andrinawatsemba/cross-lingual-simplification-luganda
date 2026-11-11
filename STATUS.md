# STATUS (update at the end of every session)

Last updated: 2026-11-11. Andy: tick or edit the "Check" boxes yourself. They are unconfirmed.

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
- [ ] 5-build Stage 1 (React site): plan and slice 1 next
- [ ] 6-ship (README, demo script, deploy)

## Open for Andy (learner checks, not done yet)
- [ ] Slice 5 look: colours, pictures, wording; title switch to English and back
- [ ] Slice 6: open a lesson, switch language, Finish lesson, see the tick, reopen app, Start fresh
- [ ] Kaggle: paste the draft cell from spec.md (`python -m src.translate_course --model base`), then review real drafts in prototype/review.py
- [ ] **Luganda labels still to fill:**
  - `[LUG: This lesson is not available.]` — not-available screen, Luganda mode only. Replace the placeholder with Andy's sentence; nothing else may guess it.
  (Supplied already, 2026-11-11: Emabega, Maliriza essomo, Tandika obuggya, Sazaamu, Yee, tandika buggya, Amasomo gategekebwa, Kino kijja okusiimuula by’otuseeko ku kyuma kino.)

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
