"""Check the data files against the report's design. Run it before every full run.

  python -m src.validate_data

Pilot texts (data/pilot_texts/pilot.csv) and test texts (data/test_texts/texts.csv) must stay
apart: the report says test texts are never used for prompt tuning. This script fails if a
pilot text appears in the test set (same id, same text, or heavy overlap).
"""
from __future__ import annotations

import sys
from pathlib import Path

from .common import ROOT, load_yaml, read_csv
from .overlap_check import build_pool, is_overlap

TEXT_COLS = ["id", "type", "topic", "text"]


def check_texts(df, label: str, errors: list[str]) -> None:
    missing = [c for c in TEXT_COLS if c not in df.columns]
    if missing:
        errors.append(f"{label}: missing columns {missing} (header must be {','.join(TEXT_COLS)})")
        return
    if df["id"].duplicated().any():
        errors.append(f"{label} has duplicate ids.")
    bad = set(df["type"]) - {"ai", "everyday"}
    if bad:
        errors.append(f"{label}: type must be 'ai' or 'everyday', found {sorted(bad)}")
    if (df["text"].str.strip() == "").any():
        errors.append(f"{label} has empty text cells.")


def validate(cfg: dict, root=ROOT) -> tuple[list[str], list[str]]:
    root = Path(root)
    errors: list[str] = []
    notes: list[str] = []

    # ---- test texts ----
    t = read_csv(root / cfg["paths"]["texts"])
    if t.empty:
        errors.append("texts.csv is empty (target: 40 'ai' + 20 'everyday').")
    else:
        check_texts(t, "texts.csv", errors)
        if "pilot" in t.columns and (t["pilot"] == "1").any():
            errors.append("texts.csv still has pilot rows (pilot=1). Pilot texts belong in "
                          "data/pilot_texts/pilot.csv (run: python -m src.migrate_pilot).")
        counts = t["type"].value_counts().to_dict()
        if counts.get("ai", 0) != 40 or counts.get("everyday", 0) != 20:
            notes.append(f"texts.csv: {counts.get('ai', 0)} ai, {counts.get('everyday', 0)} everyday (report says 40 + 20).")

    # ---- pilot texts ----
    pilot_path = root / cfg["paths"].get("pilot_texts", "data/pilot_texts/pilot.csv")
    if not pilot_path.exists():
        notes.append(f"{pilot_path.name} not found (pilot texts).")
    else:
        pl = read_csv(pilot_path)
        if pl.empty:
            notes.append("pilot.csv is empty (target: 10 pilot-only texts).")
        else:
            check_texts(pl, "pilot.csv", errors)
            if len(pl) != 10:
                notes.append(f"pilot.csv: {len(pl)} texts (report says 10).")
            if not t.empty and {"id", "text"} <= set(t.columns) and {"id", "text"} <= set(pl.columns):
                shared = set(pl["id"]) & set(t["id"])
                if shared:
                    errors.append(f"ids used in BOTH pilot and test sets: {sorted(shared)} (pilot ids should start with P_).")
                pool_normed, pool_grams = build_pool(list(t["text"]))
                for _, r in pl.iterrows():
                    if is_overlap(r["text"], pool_normed, pool_grams):
                        errors.append(f"pilot text {r['id']} overlaps a test text. Pilot and test texts must be different.")

    # ---- glossary and pairs ----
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
