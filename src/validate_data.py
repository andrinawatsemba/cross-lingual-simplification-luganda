"""Check the data files against the report's design. Run it before every full run.

  python -m src.validate_data
"""
from __future__ import annotations

import sys

from .common import ROOT, load_yaml, read_csv


def validate(cfg: dict, root=ROOT) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    notes: list[str] = []

    t = read_csv(root / cfg["paths"]["texts"])
    if t.empty:
        errors.append("texts.csv is empty (target: 40 'ai' + 20 'everyday').")
    else:
        if t["id"].duplicated().any():
            errors.append("texts.csv has duplicate ids.")
        bad = set(t["type"]) - {"ai", "everyday"}
        if bad:
            errors.append(f"texts.csv: type must be 'ai' or 'everyday', found {sorted(bad)}")
        counts = t["type"].value_counts().to_dict()
        if counts.get("ai", 0) != 40 or counts.get("everyday", 0) != 20:
            notes.append(f"texts.csv: {counts.get('ai', 0)} ai, {counts.get('everyday', 0)} everyday (report says 40 + 20).")
        if (t["text"].str.strip() == "").any():
            errors.append("texts.csv has empty text cells.")
        pilot = int((t["pilot"] == "1").sum())
        if pilot != 10:
            notes.append(f"texts.csv: {pilot} pilot texts (report says 10).")

    g = read_csv(root / cfg["paths"]["glossary"])
    filled = int(((g["term_en"].str.strip() != "") & (g["luganda"].str.strip() != "")).sum())
    if not 20 <= len(g) <= 30:
        notes.append(f"glossary.csv: {len(g)} terms (report says 20-30).")
    if filled < len(g):
        notes.append(f"glossary.csv: {len(g) - filled} terms have no Luganda yet.")

    p = read_csv(root / cfg["paths"]["pairs"])
    if not 300 <= len(p) <= 500:
        notes.append(f"pairs.csv: {len(p)} pairs (target 300-500; only needed for Phase 2B).")

    return errors, notes


def main():
    errors, notes = validate(load_yaml("settings.yaml"))
    for n in notes:
        print("note :", n)
    for e in errors:
        print("ERROR:", e)
    if errors:
        sys.exit(1)
    print("data check finished" + (" (with notes)" if notes else ": all good"))


if __name__ == "__main__":
    main()
