"""Ask page: a question in English or your own SQL, then the answer."""

import logging

import streamlit as st

import config
from modules import demo, session, ui
from modules.assistant import Answer, answer_question, run_sql

logger = logging.getLogger(__name__)


def show_question_box(database):
    st.caption("Pick a suggested question to put it in the box, or type your own.")
    with st.container(horizontal=True, key="suggestions"):
        for question in get_suggestions(database):
            st.button(question, on_click=put_in_question_box, args=(question,))

    with st.container(key="question"), st.form("ask"):
        question = st.text_input(
            f"Ask about {database['name']}",
            key="question_text",
            max_chars=config.MAX_QUESTION_LENGTH,
            placeholder=f"For example: How many {database['schema'][0].name} are there?",
        )
        asked = st.form_submit_button("Get the answer", type="primary", icon=":material/arrow_forward:")

    if asked and question.strip():
        session.add_answer(get_answer(question.strip(), database))


def get_suggestions(database):
    if database["is_demo"]:
        return demo.SAMPLE_QUESTIONS
    return [f"How many {table.name} are there?" for table in database["schema"][:4]]


def put_in_question_box(question):
    st.session_state.question_text = question


def get_answer(question, database):
    try:
        with st.spinner("Finding the answer. The first question takes longer, because the AI model has to load."):
            return answer_question(question, database["schema"], database["path"])
    except Exception:
        logger.exception("Could not answer the question")
        return Answer(question, error="Something went wrong. Please try again or rephrase your question.")


def show_sql_editor(database):
    if database["is_demo"]:
        st.caption("Pick a sample query to put it in the editor, or write your own.")
        with st.container(horizontal=True, key="samples"):
            for title, sql in demo.SAMPLE_QUERIES.items():
                st.button(title, on_click=put_in_editor, args=(sql,))

    with st.container(key="editor"), st.form("sql_editor"):
        sql = st.text_area(
            f"SQL for {database['name']}",
            key="sql_text",
            height=220,
            max_chars=config.MAX_SQL_LENGTH,
            placeholder=f'SELECT * FROM "{database["schema"][0].name}" LIMIT 10',
        )
        run = st.form_submit_button("Run the SQL", type="primary", icon=":material/play_arrow:")

    if run and sql.strip():
        session.add_answer(get_sql_answer(sql.strip(), database))


def put_in_editor(sql):
    st.session_state.sql_text = sql


def get_sql_answer(sql, database):
    # A sample query gets its own title in the history.
    title = next((title for title, sample in demo.SAMPLE_QUERIES.items() if sample == sql), "")
    try:
        with st.spinner("Running your SQL"):
            return run_sql(sql, database["schema"], database["path"], title)
    except Exception:
        logger.exception("Could not run the SQL")
        return Answer(title or "Your SQL", sql=sql, error="Something went wrong. Please check your SQL and try again.")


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
    else:
                # Numbers go on the right by default. Keep every value under its heading instead.
        left = {name: st.column_config.Column(alignment="left") for name in result.columns}
        st.dataframe(result, hide_index=True, width="content", column_config=left)


ui.show_page_title("Ask", "Type a question in plain English and the app writes the SQL, checks it and runs it. Or write the SQL yourself.")
open_now = session.get_database()

if open_now:
    if open_now["is_demo"]:
        ui.show_workspace_note(demo.WORKSPACE_NOTE)
    english_tab, sql_tab = st.tabs(["Ask in English", "Write SQL"])
    with english_tab:
        show_question_box(open_now)
    with sql_tab:
        show_sql_editor(open_now)
else:
    ui.show_empty("No database is open", "Open one, then ask your first question.")
    if st.button("Open a database", type="primary", icon=":material/database:"):
        st.switch_page("views/database.py")

if session.get_open_answer():
    with st.container(key="answer"):
        show_answer(session.get_open_answer())