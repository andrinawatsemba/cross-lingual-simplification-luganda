"""Prototype (report 3.8): pick an AI-basics topic, see the English text, the checked simple
Luganda text, and its key terms. Reads saved results, so no GPU is needed.

  streamlit run prototype/app.py
"""
from pathlib import Path

import pandas as pd
import streamlit as st

CONTENT = Path(__file__).resolve().parents[1] / "results" / "prototype_content.csv"

st.set_page_config(page_title="AI basics in simple Luganda", layout="centered")
st.title("AI basics in simple Luganda")
st.caption("A research demo. It shows evaluated outputs only. It is not a general translation tool.")

if not CONTENT.exists():
    st.warning("No content yet. Run `python -m src.build_prototype_content` first.")
    st.stop()

df = pd.read_csv(CONTENT, dtype=str, keep_default_na=False)
dev = st.sidebar.checkbox("Developer mode: show rows not yet checked", value=False)
if not dev:
    df = df[df["checked"].str.lower() == "yes"]
if df.empty:
    st.info("No checked explanations yet. A Luganda speaker must mark rows `yes` in results/prototype_content.csv.")
    st.stop()

topic = st.selectbox("Choose a topic", df["topic"].tolist())
row = df[df["topic"] == topic].iloc[0]

left, right = st.columns(2)
with left:
    st.subheader("English")
    st.write(row["english"])
with right:
    st.subheader("Luganda")
    st.write(row["luganda"])
    if row["checked"].lower() != "yes":
        st.caption("Not yet checked by a Luganda speaker.")

if row["key_terms"]:
    st.subheader("Key terms")
    for term in row["key_terms"].split(" | "):
        st.markdown(f"- {term}")
