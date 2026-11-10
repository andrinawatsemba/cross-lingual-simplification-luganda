"""Soma learner app: welcome, course home, modules, lesson list and lesson.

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
from src.progress import clear as clear_progress
from src.progress import load as load_progress
from src.progress import save as save_progress

st.set_page_config(
    page_title="Soma",
    page_icon=str(ui.ASSETS / "logo.png"),
    layout="centered",
)
ui.inject()


def go(screen: str, module_id: str | None = None, lesson_id: str | None = None) -> None:
    st.session_state["screen"] = screen
    if module_id is None:
        st.session_state.pop("module_id", None)
    else:
        st.session_state["module_id"] = module_id
    if lesson_id is None:
        st.session_state.pop("lesson_id", None)
    else:
        st.session_state["lesson_id"] = lesson_id
    st.rerun()


def go_back(back_screen: str) -> None:
    if back_screen == "lessons":
        go("lessons", st.session_state.get("module_id"))
    else:
        go(back_screen)


def initial_screen() -> str:
    """A returning learner lands on the lesson list; a new learner on welcome."""
    last_module = load_progress()["last_module"]
    if last_module:
        try:
            visible = set(learner_modules()["module_id"])
        except ContentError:
            return "welcome"
        if last_module in visible:
            st.session_state["module_id"] = last_module
            return "lessons"
    return "welcome"


def top_bar(back_screen: str | None = None) -> None:
    with st.container(horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
        if back_screen is not None:
            label = "[LUG: back]" if ui.language() == "lug" else "Back"
            if st.button(label, key=f"back_{back_screen}"):
                go_back(back_screen)
        ui.language_button()


def module_name(row) -> str:
    if ui.language() == "lug":
        return row["module_lug_approved"]
    return row["module_en"] or row["module_lug_approved"]


def lesson_title(row) -> str:
    if ui.language() == "lug":
        return row["title_lug_approved"] or row["title_en"]
    return row["title_en"] or row["title_lug_approved"]


def start_fresh() -> None:
    lang = ui.language()
    if not st.session_state.get("confirm_fresh"):
        label = "Start fresh" if lang == "eng" else "[LUG: Start fresh]"
        if st.sidebar.button(label, key="fresh"):
            st.session_state["confirm_fresh"] = True
            st.rerun()
        return
    note = (
        "This clears your progress on this device."
        if lang == "eng"
        else "[LUG: This clears your progress on this device.]"
    )
    yes = "Yes, start fresh" if lang == "eng" else "[LUG: Yes, start fresh]"
    no = "Cancel" if lang == "eng" else "[LUG: Cancel]"
    st.sidebar.warning(note)
    if st.sidebar.button(yes, key="fresh_yes"):
        clear_progress()
        for key in ("module_id", "lesson_id", "confirm_fresh"):
            st.session_state.pop(key, None)
        st.session_state["screen"] = "welcome"
        st.rerun()
    if st.sidebar.button(no, key="fresh_no"):
        st.session_state.pop("confirm_fresh", None)
        st.rerun()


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
        title = lesson_title(row)
        label = f"✓ {title}" if row["lesson_id"] in done else title
        if st.button(label, key=f"lesson_{row['lesson_id']}"):
            save_progress(done, module_id)
            go("lesson", module_id, row["lesson_id"])


def lesson_screen() -> None:
    top_bar(back_screen="lessons")
    module_id = st.session_state.get("module_id")
    lesson_id = st.session_state.get("lesson_id")
    try:
        lessons = learner_lessons(module_id)
    except ContentError:
        ui.empty_state()
        return
    rows = lessons[lessons["lesson_id"] == lesson_id]
    if rows.empty:
        ui.empty_state()
        return
    lesson = rows.iloc[0]

    st.markdown(
        f'<div class="soma-lesson-title">{html.escape(lesson_title(lesson))}</div>',
        unsafe_allow_html=True,
    )
    text = lesson["approved_lug"] if ui.language() == "lug" else lesson["text_en"]
    st.markdown(f'<div class="soma-reading">{html.escape(text)}</div>', unsafe_allow_html=True)

    finish = "Finish lesson" if ui.language() == "eng" else "[LUG: Finish lesson]"
    if st.button(finish, key="finish"):
        done = set(load_progress()["completed"]) | {lesson_id}
        save_progress(done, module_id)
        go("lessons", module_id)


if "screen" not in st.session_state:
    st.session_state["screen"] = initial_screen()

start_fresh()

screen = st.session_state["screen"]
if screen == "welcome":
    welcome()
elif screen == "home":
    home()
elif screen == "modules":
    modules_screen()
elif screen == "lessons":
    lessons_screen()
elif screen == "lesson":
    lesson_screen()
else:
    go("welcome")
