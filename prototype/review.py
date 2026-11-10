"""Soma review page — Andy's desk. A learner never opens this file.

  python -m streamlit run prototype/review.py
"""
import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.course_store import (
    ContentError,
    approve_lesson,
    approve_module,
    load_modules,
    review_rows,
    save_lesson_edit,
    save_module_edit,
)

st.set_page_config(page_title="Soma review", layout="wide")


def status_tag(row) -> str:
    return "Approved" if row.status.strip().lower() == "approved" else "Draft"


st.title("Soma review")
st.caption("Your desk. Save a working copy as often as you like; only Approve publishes.")

try:
    rows = review_rows()
    modules_by_id = {m.module_id: m for m in load_modules().itertuples()}
except ContentError as exc:
    st.error(str(exc))
    st.stop()

flash = st.session_state.pop("review_flash", None)
if flash:
    st.success(flash)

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
            st.caption(f"Module name · {status_tag(module)}")
            module_name = st.text_input(
                "Luganda module name",
                value=module.module_lug_edited or module.module_lug_draft,
                key=f"module_name_{module_id}",
            )
            save_col, approve_col = st.columns(2)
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

        for row in group.itertuples():
            title_col, tag_col = st.columns([4, 1])
            if title_col.button(row.title_en or row.lesson_id, key=f"open_{row.lesson_id}"):
                st.session_state["review_lesson_id"] = row.lesson_id
                st.rerun()
            tag_col.caption(status_tag(row))
    st.stop()

row = row_by_id[open_id]
if st.button("Back to all lessons"):
    st.session_state.pop("review_lesson_id", None)
    st.rerun()

st.subheader(row.title_en or row.lesson_id)
st.caption(f"{status_tag(row)} · {row.module_en or row.module_id}")

english_col, luganda_col = st.columns(2)
with english_col:
    st.markdown("**English**")
    st.write(row.text_en)
with luganda_col:
    st.markdown("**Luganda**")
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
    save_clicked = st.button("Save edits", key=f"save_{open_id}")
    approve_clicked = st.button("Approve", key=f"approve_{open_id}")

if save_clicked or approve_clicked:
    if not title.strip() or not text.strip():
        st.warning("The Luganda title and text cannot be empty.")
    elif save_clicked:
        save_lesson_edit(open_id, text, title)
        st.success("Saved your working copy. Learners see no change yet.")
    else:
        save_lesson_edit(open_id, text, title)
        approve_lesson(open_id)
        st.session_state["review_flash"] = "Approved. This lesson is now visible to learners."
        st.rerun()
