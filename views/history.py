"""History page: the user's last questions, kept in their own browser."""

from datetime import datetime
from zoneinfo import ZoneInfo

import streamlit as st

import config
from modules import saved_history, session, ui


def describe(answer):
    """For example: 6 rows, shop.db, 22 Dec 18:44"""
    if answer.error:
        size = "No answer"
    elif answer.result is None:
        size = "Result not kept"
    else:
        size = "1 row" if len(answer.result) == 1 else f"{len(answer.result):,} rows"
    asked_at = datetime.fromtimestamp(answer.asked_at, ZoneInfo(st.context.timezone or config.TIMEZONE))
    return f"{size}, {answer.database}, {asked_at:%d %b %H:%M}"


ui.show_page_title(
    "History",
    f"Your last {config.HISTORY_LIMIT} questions. They are saved only in this browser, for your account.",
)

for number, answer in enumerate(session.get_history()):
    with st.container(border=True):
        left, right = st.columns([4, 1], vertical_alignment="center")
        with left:
            ui.show_row(answer.question, describe(answer))
        if right.button("Continue here", key=f"open_{number}", width="stretch"):
            session.choose_answer(answer)
            st.switch_page("views/ask.py")

if session.get_history():
    with st.popover("Clear history", type="tertiary"):
        st.write("This removes all your saved questions from this browser. It cannot be undone.")
        st.button("Yes, clear it", type="primary", on_click=session.clear_history)
elif saved_history.is_loaded():
    ui.show_empty("No questions yet", "Each question you ask is kept here, with its answer.")
    if st.button("Ask a question", type="primary", icon=":material/forum:"):
        st.switch_page("views/ask.py")