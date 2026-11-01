# Decision-gate criteria (write BEFORE the full run)

Commit this file and `gate.yaml` before running any pipeline on the 60 texts. The git
commit date is your proof that the criteria were fixed before you saw results.

Date written: ____
Written before full run? yes / no

## Criterion 1: translation-step errors
Why this number: ____
Numbers are in `config/gate.yaml`.

## Criterion 2: weak Luganda from the simplification model
Why these numbers: ____

## Criterion 3: warning checks
Used as supporting evidence only. No number needed.

## Rules
- Phase 2A (fine-tune NLLB) happens in all cases.
- Phase 2B (QLoRA on Qwen2.5) happens only if criterion 2 is met.
- Every Phase 1 result is reported, whatever the gate decides.
