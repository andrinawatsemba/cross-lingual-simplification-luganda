"""Soma learner app: welcome, course home, modules and lesson list.

Only approved content is read, through ``src.course_store``.

  python -m streamlit run prototype/app.py
"""
from __future__ import annotations

import html
import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from prototype import ui
from src.course_store import ContentError, learner_lessons, learner_modules
from src.progress import load as load_progress

st.set_page_config(
    page_title="Soma",
    page_icon=str(ui.ASSETS / "logo.png"),
    layout="centered",
)
ui.inject()
st.session_state.setdefault("screen", "welcome")


def go(screen: str, module_id: str | None = None) -> None:
    st.session_state["screen"] = screen
    if module_id is None:
        st.session_state.pop("module_id", None)
    else:
        st.session_state["module_id"] = module_id
    st.rerun()


def top_bar(back_screen: str | None = None) -> None:
    with st.container(horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
        if back_screen is not None:
            label = "[LUG: back]" if ui.language() == "lug" else "Back"
            if st.button(label, key=f"back_{back_screen}"):
                go(back_screen)
        ui.language_button()


def module_name(row) -> str:
    if ui.language() == "lug":
        return row["module_lug_approved"]
    return row["module_en"] or row["module_lug_approved"]


def lesson_title(row) -> str:
    if ui.language() == "lug":
        return row["title_lug_approved"]
    return row["title_en"] or row["title_lug_approved"]


def welcome() -> None:
    ui.logo(122)
    st.markdown('<div class="soma-brand">SOMA</div>', unsafe_allow_html=True)
    st.markdown('<div class="soma-tagline">yiga mululimi lwo</div>', unsafe_allow_html=True)
    ui.hero("teacher.png", "soma-teacher")
    if st.button("tugende tusome", key="start"):
        go("home")


def home() -> None:
    top_bar(back_screen="welcome")
    ui.logo(88)
    st.markdown('<div class="soma-brand" style="font-size:2rem">SOMA</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="soma-tagline">knowledge is power (Okumanya Manyi)</div>',
        unsafe_allow_html=True,
    )
    ui.hero("ai_brain.png", "soma-brain")
    ui.section("emisomo")
    if st.button("Artificial Intelligence (amagezi agakolebwa Kompyuta)", key="course"):
        go("modules")


def modules_screen() -> None:
    top_bar(back_screen="home")
    ui.section("emisomo")
    try:
        modules = learner_modules()
    except ContentError:
        ui.empty_state()
        return
    if modules.empty:
        ui.empty_state()
        return
    for row in modules.to_dict("records"):
        if st.button(module_name(row), key=f"module_{row['module_id']}"):
            go("lessons", row["module_id"])


def lessons_screen() -> None:
    top_bar(back_screen="modules")
    module_id = st.session_state.get("module_id")
    try:
        modules = learner_modules()
        lessons = learner_lessons(module_id)
    except ContentError:
        ui.empty_state()
        return
    chosen = modules[modules["module_id"] == module_id]
    if chosen.empty or lessons.empty:
        ui.empty_state()
        return

    st.markdown(
        f'<div class="soma-section">{html.escape(module_name(chosen.iloc[0]))}</div>',
        unsafe_allow_html=True,
    )
    done = set(load_progress()["completed"])
    done_count = sum(1 for lesson_id in lessons["lesson_id"] if lesson_id in done)
    total = len(lessons)
    st.markdown(f'<div class="soma-progress">{done_count} / {total}</div>', unsafe_allow_html=True)
    st.progress(done_count / total)

    for row in lessons.to_dict("records"):
        is_done = row["lesson_id"] in done
        tick = '<span class="tick">✓</span>' if is_done else ""
        css = "soma-lesson done" if is_done else "soma-lesson"
        st.markdown(
            f'<div class="{css}">{tick}{html.escape(lesson_title(row))}</div>',
            unsafe_allow_html=True,
        )


screen = st.session_state["screen"]
if screen == "welcome":
    welcome()
elif screen == "home":
    home()
elif screen == "modules":
    modules_screen()
elif screen == "lessons":
    lessons_screen()
else:
    go("welcome")
