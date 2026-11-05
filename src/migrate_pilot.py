"""ONE-TIME helper: move the pilot rows (pilot=1) out of texts.csv into data/pilot_texts/pilot.csv.

  python -m src.migrate_pilot

What it does:
  1. Reads data/test_texts/texts.csv.
  2. Takes every row with pilot=1, gives it an id starting with P_ (AI01 -> P_AI01), and saves
     it to data/pilot_texts/pilot.csv with the columns id,type,topic,text.
  3. Rewrites texts.csv WITHOUT those rows and without the pilot column (header: id,type,topic,text).
  4. Keeps a backup of the old file as data/test_texts/texts_before_migration.csv.
Safe to run twice: if there are no pilot=1 rows, it does nothing.
"""
from __future__ import annotations

from .common import ROOT, load_yaml, read_csv, write_csv


def migrate(texts, pilot_existing=None):
    """Return (new_texts, pilot_rows). Pure function, easy to test."""
    if "pilot" not in texts.columns:
        return texts, None
    is_pilot = texts["pilot"] == "1"
    if not is_pilot.any():
        return texts.drop(columns=["pilot"]), None
    pilot = texts[is_pilot].copy()
    pilot["id"] = pilot["id"].map(lambda i: i if i.startswith("P_") else "P_" + i)
    pilot = pilot[["id", "type", "topic", "text"]]
    rest = texts[~is_pilot].drop(columns=["pilot"]).reset_index(drop=True)
    return rest, pilot.reset_index(drop=True)


def main():
    cfg = load_yaml("settings.yaml")
    texts_path = ROOT / cfg["paths"]["texts"]
    pilot_path = ROOT / cfg["paths"].get("pilot_texts", "data/pilot_texts/pilot.csv")
    texts = read_csv(texts_path)
    rest, pilot = migrate(texts)
    if pilot is None:
        print("No pilot=1 rows found in texts.csv. Nothing to move.")
        if "pilot" in texts.columns:
            write_csv(rest, texts_path)
            print("Removed the empty 'pilot' column.")
        return
    write_csv(texts, texts_path.with_name("texts_before_migration.csv"))
    write_csv(pilot, pilot_path)
    write_csv(rest, texts_path)
    print(f"Moved {len(pilot)} pilot texts to {pilot_path.relative_to(ROOT)} (ids now start with P_).")
    print(f"texts.csv now has {len(rest)} rows. Backup: {texts_path.with_name('texts_before_migration.csv').relative_to(ROOT)}")


if __name__ == "__main__":
    main()
