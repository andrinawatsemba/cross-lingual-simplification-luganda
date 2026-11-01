# Rating guide for readers (DRAFT: edit before the practice round)

Thank you for helping. You will read an English text and a Luganda text. You do not know how
the Luganda text was made. Please rate each Luganda text on three things, from 1 (worst) to 5 (best).
There are no right or wrong answers about your opinion. Say what you really think.

## 1. Simplicity: is it easy to read and understand?
| Score | Meaning |
|---|---|
| 5 | Very easy. A person who has never used a computer would follow it. |
| 4 | Easy. One or two hard words or long sentences. |
| 3 | Okay. Some parts need effort. |
| 2 | Hard. Many long sentences or difficult words. |
| 1 | Very hard or confusing. |

## 2. Fluency: is it good, natural Luganda?
| Score | Meaning |
|---|---|
| 5 | Sounds like a Luganda speaker wrote it. |
| 4 | Natural, with one or two small mistakes. |
| 3 | Understandable, but some parts sound odd. |
| 2 | Many mistakes. Hard to read. |
| 1 | Not real Luganda, or mostly nonsense. |

## 3. Meaning kept: does it say the same thing as the English?
| Score | Meaning |
|---|---|
| 5 | Same meaning. Nothing important lost or added. |
| 4 | Almost the same. One small detail changed or missing. |
| 3 | Main idea is there, but some facts are lost or changed. |
| 2 | Only part of the meaning is there. Some facts are wrong. |
| 1 | Different meaning, or mostly wrong. |

## How to do it
- Read the English first, then the Luganda.
- Do the 5-item practice sheet first. We will talk about it before the real rating.
- Fill the three columns with a whole number from 1 to 5. Use the comments column for anything odd.
- Do not try to guess which system made a text. Do not discuss scores with the other reader until you both finish.
- You can stop at any time. Take breaks. About 10-15 items at a time is fine.
- Save the file as `phase1_reader1.xlsx` (or `reader2`) and send it back.

## Consent (read out or send with the sheet)
Taking part is voluntary. Your ratings will be used only for this study. Your name will not be
published. You can stop at any time. By starting the rating you agree to take part.

---

# Error-tagging guide (for the researcher, report 3.7.4)

Count each error once, in the right column:

| Error | Meaning | Example |
|---|---|---|
| Term | A glossary or key technical term is wrong, missing or replaced by a different word | "mass number" becomes "mass" |
| Name | A person, place or organisation name is lost or changed | |
| Number | A number is lost or changed | "5" becomes "3" |

Columns end in `_trans` or `_simp`: which step caused the error?
- `_trans`: the NLLB translation step.
- `_simp`: the Qwen simplification step.
- Pipeline A: one model does both, so put its errors under `_simp`.
- Pipeline T (control): only `_trans`.
- Use the `intermediate` column to find the step: for B it is the Luganda after NLLB; for C it is the English after Qwen.

The `auto_missing_*` columns are hints only. Luganda words change shape, so always read and decide.
