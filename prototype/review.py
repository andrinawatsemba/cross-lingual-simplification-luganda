"""Soma review page — Andy's desk. A learner never opens this file.

  python -m streamlit run prototype/review.py
"""
import re
import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.common import read_csv
from src.course_store import (
    GLOSSARY_HANDLINGS,
    ContentError,
    approve_module,
    lesson_status,
    load_glossary_terms,
    load_modules,
    reset_lesson_to_draft,
    reset_module_to_draft,
    review_rows,
    save_lesson_edit,
    save_module_edit,
    save_term_edit,
    term_status,
)
from src.error_tagging import auto_hints, load_glossary
from src.review_actions import (
    approve_and_export,
    approve_term_and_export,
    site_message,
    term_message,
    unpublish_and_export,
    unpublish_term_and_export,
)

st.set_page_config(page_title="Soma review", layout="wide")


def module_tag(status: str) -> str:
    return "Approved" if str(status).strip().lower() == "approved" else "Draft"


def key_term_marks(english: str, luganda: str, glossary):
    missing = {
        term for term in auto_hints(english, luganda, glossary)["auto_missing_terms"].split("; ")
        if term
    }
    return [
        (term, term not in missing)
        for term, _variants in glossary
        if re.search(rf"\b{re.escape(term.lower())}\b", english.lower())
    ]


HANDLING_LABELS = {
    "": "No handling chosen",
    "translated": "Translated into Luganda",
    "kept_english": "Kept in English",
    "kept_english_with_hint": "Kept in English, with a Luganda hint",
}


def term_tag(row) -> str:
    handling = HANDLING_LABELS.get(str(row["handling"]).strip(), str(row["handling"]))
    return f"{term_status(row)} · {handling}"


def glossary_screen() -> None:
    try:
        terms = load_glossary_terms()
    except ContentError as exc:
        st.error(str(exc))
        return

    approved = sum(term_status(row._asdict()) != "Draft" for row in terms.itertuples())
    st.header("Glossary")
    st.caption(
        f"{approved} of {len(terms)} terms approved. Each entry needs a handling "
        "choice, a Luganda term and a Luganda explanation before Approve."
    )

    open_id = st.session_state.get("review_term_id")
    if open_id not in set(terms["term_id"]):
        open_id = None
        st.session_state.pop("review_term_id", None)

    if open_id is None:
        for row in terms.itertuples():
            name_col, tag_col = st.columns([4, 1])
            if name_col.button(row.term_en, key=f"open_term_{row.term_id}"):
                st.session_state["review_term_id"] = row.term_id
                st.rerun()
            tag_col.caption(term_tag(row._asdict()))
        return

    term = terms.set_index("term_id").loc[open_id]
    if st.button("Back to all terms"):
        st.session_state.pop("review_term_id", None)
        st.rerun()

    st.subheader(term["term_en"])
    st.caption(term_tag(term))
    st.markdown("**English explanation**")
    st.write(term["explain_en"])
    if not term["explain_lug_draft"].strip():
        st.caption("No machine draft for this explanation.")

    options = ["", *GLOSSARY_HANDLINGS]
    current = term["handling"] if term["handling"] in options else ""
    handling = st.selectbox(
        "How this term is handled",
        options,
        index=options.index(current),
        format_func=lambda value: HANDLING_LABELS[value],
        key=f"handling_{open_id}",
    )
    term_box = st.text_input(
        "Luganda term",
        value=term["term_lug_edited"] or term["term_lug_draft"],
        key=f"term_{open_id}",
    )
    explain_box = st.text_area(
        "Luganda explanation",
        value=term["explain_lug_edited"] or term["explain_lug_draft"],
        key=f"explain_{open_id}",
        height=140,
    )

    save_col, approve_col, unpublish_col = st.columns(3)
    save_clicked = save_col.button("Save edit", key=f"term_save_{open_id}")
    approve_clicked = approve_col.button("Approve", key=f"term_approve_{open_id}")
    unpublish_clicked = False
    if str(term["status"]).strip().lower() == "approved":
        unpublish_clicked = unpublish_col.button("Unpublish", key=f"term_unpublish_{open_id}")

    if not (save_clicked or approve_clicked or unpublish_clicked):
        return

    if unpublish_clicked:
        result = unpublish_term_and_export(open_id)
    elif save_clicked:
        save_term_edit(open_id, handling, term_box, explain_box)
        st.session_state["review_flash"] = "Saved your working copy. Learners see no change yet."
        st.rerun()
    elif not handling:
        st.warning("Choose how this term is handled before approving it.")
        return
    elif not term_box.strip() or not explain_box.strip():
        st.warning("The Luganda term and explanation cannot be empty.")
        return
    else:
        save_term_edit(open_id, handling, term_box, explain_box)
        result = approve_term_and_export(open_id)

    st.session_state["review_flash"] = (
        term_message("approved" if approve_clicked else "unpublished", result["lessons"])
        if result["ok"]
        else result["error"]
    )
    st.session_state["review_flash_kind"] = "success" if result["ok"] else "warning"
    st.rerun()


st.title("Soma review")
st.caption("Your desk. Save a working copy as often as you like; only Approve publishes.")

try:
    rows = review_rows()
    modules_by_id = {m.module_id: m for m in load_modules().itertuples()}
except ContentError as exc:
    st.error(str(exc))
    st.stop()

try:
    glossary = load_glossary(read_csv(ROOT / "data/glossary/glossary.csv"))
except (FileNotFoundError, KeyError):
    glossary = []

flash = st.session_state.pop("review_flash", None)
flash_kind = st.session_state.pop("review_flash_kind", "success")
if flash:
    if flash_kind == "warning":
        st.warning(flash)
    else:
        st.success(flash)

view = st.sidebar.radio("View", ["Lessons", "Glossary"], key="review_view")
if view == "Glossary":
    glossary_screen()
    st.stop()

if rows.empty:
    st.info("No lessons yet. Add rows to content/course.csv, then reload this page.")
    st.stop()

row_by_id = {r.lesson_id: r for r in rows.itertuples()}
open_id = st.session_state.get("review_lesson_id")
if open_id not in row_by_id:
    open_id = None
    st.session_state.pop("review_lesson_id", None)

if open_id is None:
    for (module_id, module_en), group in rows.groupby(["module_id", "module_en"], sort=False):
        module = modules_by_id.get(module_id)
        if module is None:
            st.subheader(module_id)
        else:
            st.subheader(module_en or module_id)
            st.caption(f"Module name · {module_tag(module.status)}")
            if not module.module_lug_draft.strip():
                st.caption("No machine draft for this module name.")
            module_name = st.text_input(
                "Luganda module name",
                value=module.module_lug_edited or module.module_lug_draft,
                key=f"module_name_{module_id}",
            )
            save_col, approve_col, reset_col = st.columns(3)
            if save_col.button("Save module name", key=f"module_save_{module_id}"):
                if not module_name.strip():
                    st.warning("The Luganda module name cannot be empty.")
                else:
                    save_module_edit(module_id, module_name)
                    st.success("Saved the module name. Learners see no change yet.")
            if approve_col.button("Approve module", key=f"module_approve_{module_id}"):
                if not module_name.strip():
                    st.warning("The Luganda module name cannot be empty.")
                else:
                    save_module_edit(module_id, module_name)
                    approve_module(module_id)
                    st.session_state["review_flash"] = "Module name approved."
                    st.rerun()
            if reset_col.button("Reset module name", key=f"module_reset_{module_id}"):
                reset_module_to_draft(module_id)
                st.session_state.pop(f"module_name_{module_id}", None)
                st.session_state["review_flash"] = "Module name reset to the NLLB draft."
                st.rerun()

        for row in group.itertuples():
            title_col, tag_col = st.columns([4, 1])
            if title_col.button(row.title_en or row.lesson_id, key=f"open_{row.lesson_id}"):
                st.session_state["review_lesson_id"] = row.lesson_id
                st.rerun()
            tag_col.caption(lesson_status(row._asdict()))
    st.stop()

row = row_by_id[open_id]
if st.button("Back to all lessons"):
    st.session_state.pop("review_lesson_id", None)
    st.rerun()

st.subheader(row.title_en or row.lesson_id)
st.caption(f"{lesson_status(row._asdict())} · {row.module_en or row.module_id}")

english_col, luganda_col = st.columns(2)
with english_col:
    st.markdown("**English**")
    st.write(row.text_en)
with luganda_col:
    st.markdown("**Luganda**")
    if not row.draft_lug.strip():
        st.caption("No machine draft for this lesson.")
    title = st.text_input(
        "Luganda title",
        value=row.title_lug_edited or row.title_lug_draft,
        key=f"title_{open_id}",
    )
    text = st.text_area(
        "Luganda lesson text",
        value=row.edited_lug or row.draft_lug,
        key=f"text_{open_id}",
        height=420,
    )
    save_col, reset_col = st.columns(2)
    save_clicked = save_col.button("Save edits", key=f"save_{open_id}")
    reset_clicked = reset_col.button("Reset to NLLB draft", key=f"reset_{open_id}")
    approve_col, unpublish_col = st.columns(2)
    approve_clicked = approve_col.button("Approve", key=f"approve_{open_id}")
    unpublish_clicked = False
    if str(row.status).strip().lower() == "approved":
        unpublish_clicked = unpublish_col.button("Unpublish", key=f"unpublish_{open_id}")

st.divider()
st.markdown("**Key terms**")
if not glossary:
    st.caption("No glossary entry has a Luganda rendering yet, so there is nothing to check.")
else:
    marks = key_term_marks(row.text_en, text, glossary)
    if not marks:
        st.caption("No glossary terms found in this lesson's English text.")
    for term, present in marks:
        st.markdown(f"- {term}: {'present' if present else '**missing**'}")

if save_clicked or reset_clicked or approve_clicked or unpublish_clicked:
    if reset_clicked:
        reset_lesson_to_draft(open_id)
        st.session_state.pop(f"title_{open_id}", None)
        st.session_state.pop(f"text_{open_id}", None)
        st.session_state["review_flash"] = "Working copy cleared. The NLLB draft is back in the box."
        st.rerun()
    elif unpublish_clicked:
        result = unpublish_and_export(open_id)
        st.session_state["review_flash"] = (
            site_message(result["lessons"]) if result["ok"] else result["error"]
        )
        st.session_state["review_flash_kind"] = "success" if result["ok"] else "warning"
        st.rerun()
    elif not title.strip() or not text.strip():
        st.warning("The Luganda title and text cannot be empty.")
    elif save_clicked:
        save_lesson_edit(open_id, text, title)
        st.session_state["review_flash"] = "Saved your working copy. Learners see no change yet."
        st.rerun()
    else:
        save_lesson_edit(open_id, text, title)
        result = approve_and_export(open_id)
        st.session_state["review_flash"] = (
            site_message(result["lessons"]) if result["ok"] else result["error"]
        )
        st.session_state["review_flash_kind"] = "success" if result["ok"] else "warning"
        st.rerun()
