"""Fill empty Luganda draft cells with NLLB. Runs on Kaggle with a GPU, never on this laptop.

  python -m src.translate_course --model base
  python -m src.translate_course --model finetuned

Only empty cells are filled: draft_lug from text_en, title_lug_draft from title_en,
module_lug_draft from module_en, explain_lug_draft from explain_en. Edited, approved
and status columns are never touched.
"""
from __future__ import annotations

import argparse
from pathlib import Path

from .common import load_yaml
from .course_store import (
    CONTENT_DIR,
    load_glossary_terms,
    load_lessons,
    load_modules,
    write_glossary_terms,
    write_lessons,
    write_modules,
)


def fill_empty_drafts(lessons, modules, translate):
    """Return copies with only the empty draft cells filled, and how many were filled."""
    lessons = lessons.copy()
    modules = modules.copy()
    filled = 0

    for i, row in lessons.iterrows():
        if not row["draft_lug"].strip() and row["text_en"].strip():
            lessons.at[i, "draft_lug"] = translate(row["text_en"])
            filled += 1
        if not row["title_lug_draft"].strip() and row["title_en"].strip():
            lessons.at[i, "title_lug_draft"] = translate(row["title_en"])
            filled += 1

    for i, row in modules.iterrows():
        if not row["module_lug_draft"].strip() and row["module_en"].strip():
            modules.at[i, "module_lug_draft"] = translate(row["module_en"])
            filled += 1

    return lessons, modules, filled


def needs_drafts(lessons, modules) -> bool:
    lesson_text = (lessons["draft_lug"].str.strip() == "") & (lessons["text_en"].str.strip() != "")
    lesson_title = (
        (lessons["title_lug_draft"].str.strip() == "") & (lessons["title_en"].str.strip() != "")
    )
    module_name = (
        (modules["module_lug_draft"].str.strip() == "") & (modules["module_en"].str.strip() != "")
    )
    return bool(lesson_text.any() or lesson_title.any() or module_name.any())


def fill_empty_glossary_drafts(glossary, translate):
    """Draft only empty Luganda explanations; the term form is Andy's decision."""
    glossary = glossary.copy()
    filled = 0
    for i, row in glossary.iterrows():
        if not row["explain_lug_draft"].strip() and row["explain_en"].strip():
            glossary.at[i, "explain_lug_draft"] = translate(row["explain_en"])
            filled += 1
    return glossary, filled


def needs_glossary_drafts(glossary) -> bool:
    return bool(
        (
            (glossary["explain_lug_draft"].str.strip() == "")
            & (glossary["explain_en"].str.strip() != "")
        ).any()
    )


def build_translator(model: str):
    from .models import Translator

    settings = load_yaml("settings.yaml")
    name = settings["models"]["nllb"] if model == "base" else settings["models"]["nllb_finetuned"]
    return Translator(name, num_beams=settings["generation"]["num_beams"])


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", choices=("base", "finetuned"), default="base")
    parser.add_argument("--content-dir", default=str(CONTENT_DIR))
    args = parser.parse_args(argv)

    content_dir = Path(args.content_dir)
    lessons = load_lessons(content_dir)
    modules = load_modules(content_dir)
    glossary_path = content_dir / "glossary.csv"
    glossary = load_glossary_terms(content_dir) if glossary_path.exists() else None

    if not needs_drafts(lessons, modules) and not (
        glossary is not None and needs_glossary_drafts(glossary)
    ):
        print("No empty draft cells; nothing to do.")
        return

    translator = build_translator(args.model)
    lessons, modules, filled = fill_empty_drafts(lessons, modules, translator.translate)

    if filled:
        write_lessons(lessons, content_dir)
        write_modules(modules, content_dir)

    message = f"Filled {filled} empty draft cell(s) with {args.model} NLLB"
    if glossary is not None:
        glossary, glossary_filled = fill_empty_glossary_drafts(
            glossary, translator.translate
        )
        if glossary_filled:
            write_glossary_terms(glossary, content_dir)
        message += f" and {glossary_filled} glossary explanation(s)"
    print(message + ".")


if __name__ == "__main__":
    main()
