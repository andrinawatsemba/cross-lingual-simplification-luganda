"""Shared look and small pieces for the Soma learner screens.

The palette and images follow ``devpost/spec.md > Look and Feel``. Nothing here
touches content: screens get their text from ``src.course_store`` only.
"""
from __future__ import annotations

import base64
from pathlib import Path

import streamlit as st

ASSETS = Path(__file__).resolve().parent / "assets"

BLUE = "#1F4E79"
BROWN = "#8B5A2B"
BG = "#FAF6EF"
INK = "#26313A"

CSS = f"""
<style>
.stApp {{ background: {BG}; color: {INK}; }}
[data-testid="stToolbar"], [data-testid="stDecoration"], [data-testid="stStatusWidget"] {{ display: none; }}
header[data-testid="stHeader"] {{ display: none; }}
.block-container {{ max-width: 760px; padding-top: 1.4rem; padding-bottom: 3rem; }}
html, body, [class*="css"] {{ font-family: "Segoe UI", system-ui, sans-serif; font-size: 19px; }}
h1, h2, h3 {{ font-family: Georgia, "Times New Roman", serif; color: {BLUE}; letter-spacing: .01em; }}
p {{ line-height: 1.65; }}
.stButton > button {{
  width: 100%; border-radius: 10px; background: {BLUE}; color: {BG};
  border: 1px solid {BLUE}; font-size: 1.02rem; padding: .6rem 1rem;
}}
.stButton > button:hover {{ background: {BROWN}; border-color: {BROWN}; color: #FFFFFF; }}
.st-key-lang_switch button, .st-key-back_home button, .st-key-back_welcome button,
.st-key-back_modules button, .st-key-back_lessons button {{
  width: auto; background: transparent; color: {BROWN}; border: 1px solid {BROWN};
  font-size: .88rem; padding: .3rem .85rem;
}}
.st-key-lang_switch button:hover, .st-key-back_home button:hover,
.st-key-back_welcome button:hover, .st-key-back_modules button:hover,
.st-key-back_lessons button:hover {{
  background: {BROWN}; color: #FFFFFF;
}}
.stProgress > div > div > div > div {{ background-color: {BROWN}; }}
.soma-brand {{ text-align: center; font-family: Georgia, "Times New Roman", serif;
  letter-spacing: .34em; font-size: 2.5rem; color: {BLUE}; margin: .3rem 0 0; }}
.soma-tagline {{ text-align: center; color: {BROWN}; font-size: 1.15rem; margin-top: .1rem; }}
.soma-hero {{ text-align: center; margin: 1.1rem 0 .3rem; }}
.soma-hero img {{ width: min(300px, 78%); }}
.soma-teacher img {{ animation: soma-bob 4.5s ease-in-out infinite; }}
.soma-brain img {{ animation: soma-breathe 6s ease-in-out infinite; }}
@keyframes soma-bob {{
  0%, 100% {{ transform: translateY(0) rotate(-1deg); }}
  50% {{ transform: translateY(-9px) rotate(1deg); }}
}}
@keyframes soma-breathe {{
  0%, 100% {{ transform: scale(1); }}
  50% {{ transform: scale(1.03); }}
}}
.soma-logo {{ display: block; margin: 0 auto; border-radius: 12px; }}
.soma-section {{ font-family: Georgia, "Times New Roman", serif; color: {BLUE};
  font-size: 1.5rem; margin: 1.2rem 0 .4rem; }}
.soma-empty {{ background: #FFFFFF; border: 1px dashed #C9B79C; border-radius: 12px;
  padding: 2rem 1.25rem; text-align: center; color: {BROWN};
  font-family: Georgia, "Times New Roman", serif; font-size: 1.12rem; }}
.soma-progress {{ color: {BROWN}; font-size: .95rem; margin: .2rem 0 .1rem; }}
.soma-lesson-title {{ font-family: Georgia, "Times New Roman", serif; color: {BLUE};
  font-size: 1.7rem; line-height: 1.3; margin: .3rem 0 .9rem; }}
.soma-reading {{ background: #FFFFFF; border: 1px solid #E6DCCB; border-radius: 12px;
  padding: 1.1rem 1.2rem; white-space: pre-wrap; font-size: 1.06rem; line-height: 1.75; }}
[class*="st-key-lesson_"] button {{ background: #FFFFFF; color: {INK};
  border: 1px solid #E6DCCB; border-radius: 10px; text-align: left;
  justify-content: flex-start; font-weight: 400; padding: .8rem .95rem; }}
[class*="st-key-lesson_"] button:hover {{ background: #F3EADB; border-color: {BROWN}; color: {INK}; }}
[data-testid="stSidebar"] {{ background: #F3EADB; }}
</style>
"""


def inject() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


def _data_uri(name: str) -> str:
    raw = (ASSETS / name).read_bytes()
    return "data:image/png;base64," + base64.b64encode(raw).decode("ascii")


def logo(width: int = 108) -> None:
    st.markdown(
        f'<img class="soma-logo" style="width:{width}px" src="{_data_uri("logo.png")}" alt="Soma">',
        unsafe_allow_html=True,
    )


def hero(name: str, css_class: str = "") -> None:
    st.markdown(
        f'<div class="soma-hero {css_class}"><img src="{_data_uri(name)}" alt=""></div>',
        unsafe_allow_html=True,
    )


def section(text: str) -> None:
    st.markdown(f'<div class="soma-section">{text}</div>', unsafe_allow_html=True)


def empty_state() -> None:
    st.markdown(
        '<div class="soma-empty">[LUG: lessons are being prepared]</div>',
        unsafe_allow_html=True,
    )


def language() -> str:
    """The learner's chosen language for titles: 'lug' (default) or 'eng'."""
    st.session_state.setdefault("lang", "lug")
    return st.session_state["lang"]


def language_button() -> None:
    """One button that switches titles between Luganda and English."""
    current = language()
    label = "English" if current == "lug" else "Luganda"
    if st.button(label, key="lang_switch"):
        st.session_state["lang"] = "eng" if current == "lug" else "lug"
        st.rerun()
