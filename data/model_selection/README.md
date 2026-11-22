# Model selection items (selection-only)

These 30 items are used for one thing: choosing which base model to fine-tune.
They are **not** training data and they are **not** the future 60-text test set.

- `items.csv` — `id, english, reference_lug`. The reference Luganda is human-approved text.
- `items_sources.csv` — where each item came from (lesson or glossary row).

Rules:

- Never train on these items, and never add them to `data/parallel/`, `data/simplification_pairs/` or the test set.
- Keep them separate from the 60-text test set used for the main experiment.
- Machine output from these items is never learner-facing. It is written only to
  `outputs/model_selection/` and `results/model_selection/`, never to `content/`, `web/` or the approved export.
- Do not edit the items or the reference text in this folder without Andrina's approval.
