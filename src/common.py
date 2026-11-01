"""Shared helpers: paths, config loading, table I/O and small text utilities."""
from __future__ import annotations

import re
from pathlib import Path

import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
EN, LUG = "eng_Latn", "lug_Latn"  # NLLB language codes

RATING_COLS = ["simplicity", "fluency", "meaning_kept"]
ERROR_COLS = ["term_trans", "term_simp", "name_trans", "name_simp", "num_trans", "num_simp"]


# ---------- config ----------
def load_yaml(name: str, root: Path = ROOT) -> dict:
    with open(Path(root) / "config" / name, encoding="utf-8") as f:
        return yaml.safe_load(f)


# ---------- tables ----------
def read_csv(path) -> pd.DataFrame:
    """Read everything as text so ids like '007' and Luganda characters survive."""
    return pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8-sig")


def read_table(path) -> pd.DataFrame:
    """Read a .csv or .xlsx (what readers send back) as text; blanks become ''."""
    p = Path(path)
    if p.suffix.lower() in (".xlsx", ".xls"):
        df = pd.read_excel(p, dtype=str)
    else:
        df = pd.read_csv(p, dtype=str, encoding="utf-8-sig")
    return df.fillna("")


def write_csv(df: pd.DataFrame, path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False, encoding="utf-8")


def write_xlsx(df, path, scale_cols=(), scale=(1, 5), wrap_cols=(), wrap_width=45) -> None:
    """Excel file with wrapped text and 1-5 dropdown-style validation on scale_cols.

    Excel opens .xlsx with Luganda characters correctly (plain .csv often does not).
    """
    from openpyxl import load_workbook
    from openpyxl.styles import Alignment, Font
    from openpyxl.utils import get_column_letter
    from openpyxl.worksheet.datavalidation import DataValidation

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    cols = list(df.columns)
    df.to_excel(path, index=False, sheet_name="sheet", engine="openpyxl")
    wb = load_workbook(path)  # reopen to add formatting
    ws = wb.active
    ws.freeze_panes = "A2"
    for j, col in enumerate(cols, start=1):
        letter = get_column_letter(j)
        ws.column_dimensions[letter].width = wrap_width if col in wrap_cols else max(12, min(28, len(col) + 4))
        ws.cell(1, j).font = Font(bold=True)
        if col in wrap_cols:
            for r in range(2, len(df) + 2):
                ws.cell(r, j).alignment = Alignment(wrap_text=True, vertical="top")
    for col in scale_cols:
        letter = get_column_letter(cols.index(col) + 1)
        dv = DataValidation(
            type="whole", operator="between", formula1=str(scale[0]), formula2=str(scale[1]),
            allow_blank=True, showErrorMessage=True,
            error=f"Enter a whole number from {scale[0]} to {scale[1]}",
        )
        ws.add_data_validation(dv)
        dv.add(f"{letter}2:{letter}{len(df) + 1}")
    wb.save(path)


# ---------- text ----------
def words(text: str) -> list[str]:
    return re.findall(r"\w+", text.lower(), flags=re.UNICODE)


def norm(text: str) -> str:
    """Lowercase, no punctuation, single spaces: used for matching."""
    return " ".join(words(text))


def split_sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    return [p for p in parts if p]


def find_numbers(text: str) -> list[str]:
    """Numbers as written, with thousands commas removed ('1,000' -> '1000')."""
    return [n.replace(",", "") for n in re.findall(r"\d+(?:[.,]\d+)?", text)]


def find_names(text: str) -> list[str]:
    """Capitalised words that are not the first word of a sentence (rough guess at names)."""
    names = []
    for sent in split_sentences(text):
        for tok in sent.split()[1:]:
            tok = tok.strip(".,;:!?\"'()[]")
            if len(tok) > 1 and tok[0].isupper() and not tok.isupper():
                names.append(tok)
    return names
