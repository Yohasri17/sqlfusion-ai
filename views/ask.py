"""Ask page: a question in English, then the answer, the SQL and an explanation."""

import logging

import streamlit as st

import config
from modules import session, ui
from modules.assistant import Answer, answer_question

logger = logging.getLogger(__name__)


def show_question_box(database):
    with st.container(key="question"), st.form("ask"):
        question = st.text_input(
            f"Ask about {database['name']}",
            max_chars=config.MAX_QUESTION_LENGTH,
            placeholder=f"For example: How many {database['schema'][0].name} are there?",
        )
        asked = st.form_submit_button("Get the answer", type="primary", icon=":material/arrow_forward:")

    if asked and question.strip():
        session.add_answer(get_answer(question.strip(), database))


def get_answer(question, database):
    try:
        with st.spinner("Finding the answer. The first question takes longer, because the AI model has to load."):
            return answer_question(question, database["schema"], database["path"])
    except Exception:
        logger.exception("Could not answer the question")
        return Answer(question, error="Something went wrong. Please try again or rephrase your question.")


def show_answer(answer):
    """Show only the parts that the answer has."""
    ui.show_question(answer.question)
    if answer.error:
        st.error(answer.error)
    if answer.result is not None:
        ui.show_label("Answer")
        show_result(answer.result)
    if answer.explanation:
        st.write(answer.explanation)
    if answer.sql:
        ui.show_label("SQL")
        st.code(answer.sql, language="sql", wrap_lines=True)


def show_result(result):
    if result.empty:
        st.info("The query worked but found no rows.")
    elif result.shape == (1, 1):  # one value, so show it large
        value = result.iat[0, 0]
        ui.show_big_value("No value" if value is None else str(value), str(result.columns[0]))
    else:
        st.dataframe(result, hide_index=True)


ui.show_page_title("Ask", "Type a question in plain English. The app writes the SQL, checks it and runs it.")
open_now = session.get_database()

if open_now:
    show_question_box(open_now)
else:
    ui.show_empty("No database is open", "Open one, then ask your first question.")
    if st.button("Open a database", type="primary", icon=":material/database:"):
        st.switch_page("views/database.py")

if session.get_open_answer():
    with st.container(key="answer"):
        show_answer(session.get_open_answer())