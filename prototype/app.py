"""Slice 1 learner app: reads approved content only.

  python -m streamlit run prototype/app.py
"""
import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.course_store import ContentError, learner_lessons, learner_modules

st.set_page_config(page_title="Soma", layout="centered")
st.title("Soma")

try:
    modules = learner_modules()
except ContentError:
    st.info("[LUG: lessons are being prepared]")
    st.stop()

if modules.empty:
    st.info("[LUG: lessons are being prepared]")
    st.stop()

labels = dict(zip(modules["module_id"], modules["module_lug_approved"]))
chosen = st.session_state.get("module_id")
if chosen not in labels:
    chosen = None
    st.session_state.pop("module_id", None)

if chosen is None:
    for module_id, label in labels.items():
        if st.button(label, key=f"module_{module_id}"):
            st.session_state["module_id"] = module_id
            st.rerun()
    st.stop()

lessons = learner_lessons(chosen)
st.subheader(labels[chosen])
if st.button("[LUG: back]"):
    st.session_state.pop("module_id", None)
    st.rerun()

if lessons.empty:
    st.info("[LUG: lessons are being prepared]")
else:
    for row in lessons.itertuples():
        st.markdown(f"- {row.title_lug_approved}")
