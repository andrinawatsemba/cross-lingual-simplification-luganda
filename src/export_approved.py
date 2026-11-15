"""Export the learner site's data from the approved content only.

This is the kernel's enforcement point. The file it writes carries approved
versions, and nothing else: no draft, working copy, status or review date.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from src.course_store import (
    CONTENT_DIR,
    ContentError,
    learner_lessons,
    learner_modules,
    learner_terms,
    load_glossary_terms,
)

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = ROOT / "web" / "public" / "data" / "approved.json"
SCHEMA_VERSION = 1
DEFAULT_LANGUAGE = "lug"
LANGUAGES = ["lug", "eng"]
APPROVED = "approved"
PLACEHOLDER_MARKER = "[LUG:"


class ExportError(RuntimeError):
    """Content cannot be exported safely."""


def _checked(column: str, value: str, record_id: str) -> str:
    if PLACEHOLDER_MARKER in value:
        raise ExportError(
            f"{column} for {record_id} still contains placeholder text: {value}"
        )
    return value


def _key_terms(value: str) -> list[str]:
    return [term.strip() for term in value.split(";") if term.strip()]


def _term_entries(terms: list[str], glossary: dict[str, tuple[str, str]]) -> list[dict]:
    return [
        {"term": glossary[term][0], "explanation": glossary[term][1]}
        for term in terms
        if term in glossary
    ]


def _english_glossary(content_dir: Path) -> dict[str, tuple[str, str]]:
    entries = {}
    for row in load_glossary_terms(content_dir).to_dict("records"):
        term = _checked("term_en", str(row["term_en"]).strip(), str(row["term_id"]))
        explain = _checked(
            "explain_en", str(row["explain_en"]).strip(), str(row["term_id"])
        )
        entries[term] = (term, explain)
    return entries


def _luganda_glossary(content_dir: Path) -> dict[str, tuple[str, str]]:
    """Only approved terms with both Luganda sides approved, whatever the handling."""
    entries = {}
    for row in learner_terms(content_dir=content_dir).to_dict("records"):
        term = _checked(
            "term_lug_approved", str(row["term_lug_approved"]), str(row["term_id"])
        )
        explain = _checked(
            "explain_lug_approved", str(row["explain_lug_approved"]), str(row["term_id"])
        )
        entries[str(row["term_en"])] = (term, explain)
    return entries


def _write(payload: dict, output_path: Path) -> None:
    """Write through a temporary file so a failure keeps the old export."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    tmp = output_path.with_name(output_path.name + ".tmp")
    try:
        with tmp.open("w", encoding="utf-8", newline="\n") as handle:
            json.dump(payload, handle, ensure_ascii=False, indent=2)
            handle.write("\n")
        os.replace(tmp, output_path)
    finally:
        if tmp.exists():
            tmp.unlink()


def export_approved(
    output_path: Path = DEFAULT_OUTPUT,
    content_dir: Path = CONTENT_DIR,
) -> int:
    """Write the site data and return how many lessons are live."""
    modules = learner_modules(content_dir=content_dir)
    lessons = learner_lessons(content_dir=content_dir)
    english_glossary = _english_glossary(content_dir)
    luganda_glossary = _luganda_glossary(content_dir)

    by_module: dict[str, list[dict]] = {}
    for lesson in lessons.to_dict("records"):
        by_module.setdefault(str(lesson["module_id"]), []).append(lesson)

    payload_modules = []
    live_lessons = 0
    for module in modules.to_dict("records"):
        module_id = str(module["module_id"])
        payload_lessons = []
        for lesson in by_module.get(module_id, []):
            lesson_id = str(lesson["lesson_id"])
            title_en = _checked("title_en", str(lesson["title_en"]), lesson_id)
            text_en = _checked("text_en", str(lesson["text_en"]), lesson_id)
            title_lug = _checked(
                "title_lug_approved",
                str(lesson["title_lug_approved"]).strip() or title_en,
                lesson_id,
            )
            text_lug = _checked("approved_lug", str(lesson["approved_lug"]), lesson_id)
            key_terms = _checked("key_terms", str(lesson["key_terms"]), lesson_id)
            term_list = _key_terms(key_terms)
            payload_lessons.append(
                {
                    "id": lesson_id,
                    "order": int(lesson["lesson_order"]),
                    "keyTerms": term_list,
                    "versions": {
                        "eng": {
                            "title": title_en,
                            "text": text_en,
                            "stage": APPROVED,
                            "keyTerms": _term_entries(term_list, english_glossary),
                        },
                        "lug": {
                            "title": title_lug,
                            "text": text_lug,
                            "stage": APPROVED,
                            "keyTerms": _term_entries(term_list, luganda_glossary),
                        },
                    },
                }
            )

        name_en = _checked("module_en", str(module["module_en"]), module_id)
        name_lug = _checked(
            "module_lug_approved", str(module["module_lug_approved"]), module_id
        )
        payload_modules.append(
            {
                "id": module_id,
                "order": int(module["module_order"]),
                "versions": {
                    "eng": {"name": name_en, "stage": APPROVED},
                    "lug": {"name": name_lug, "stage": APPROVED},
                },
                "lessons": payload_lessons,
            }
        )
        live_lessons += len(payload_lessons)

    payload = {
        "schemaVersion": SCHEMA_VERSION,
        "defaultLanguage": DEFAULT_LANGUAGE,
        "languages": LANGUAGES,
        "modules": payload_modules,
    }
    _write(payload, Path(output_path))
    return live_lessons


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Export approved Soma content for the learner site."
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
        help=f"where to write the site data (default: {DEFAULT_OUTPUT})",
    )
    args = parser.parse_args(argv)
    try:
        count = export_approved(output_path=args.output)
    except (ContentError, ExportError) as exc:
        print(f"Export failed: {exc}")
        return 1
    noun = "lesson" if count == 1 else "lessons"
    print(f"Exported {count} {noun} to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
