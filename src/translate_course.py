"""Fill empty Luganda draft cells with NLLB. Runs on Kaggle with a GPU, never on this laptop.

  python -m src.translate_course --model base
  python -m src.translate_course --model finetuned

Only empty cells are filled: draft_lug from text_en, title_lug_draft from title_en,
module_lug_draft from module_en. Edited, approved and status columns are never touched.
"""
from __future__ import annotations

import argparse
from pathlib import Path

from .common import load_yaml
from .course_store import (
    CONTENT_DIR,
    load_lessons,
    load_modules,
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

    if not needs_drafts(lessons, modules):
        print("No empty draft cells; nothing to do.")
        return

    translator = build_translator(args.model)
    lessons, modules, filled = fill_empty_drafts(lessons, modules, translator.translate)

    if filled:
        write_lessons(lessons, content_dir)
        write_modules(modules, content_dir)
    print(f"Filled {filled} empty draft cell(s) with {args.model} NLLB.")


if __name__ == "__main__":
    main()
