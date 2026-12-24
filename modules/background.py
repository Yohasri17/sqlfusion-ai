"""Finds answers in the background, so they continue while the user opens other pages."""

import logging
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache

import streamlit as st

import config
from modules import demo, session
from modules.assistant import Answer, answer_question
from modules.schema_reader import read_schema
from modules.sql_generator import generate_sql

logger = logging.getLogger(__name__)

# Shared by all visitors. The model still answers one question at a time (see ai_model.py).
workers = ThreadPoolExecutor(max_workers=4)


# ---------- The user's question ----------

def start_question(question, database):
    """Start the work and return at once. Each visitor has their own job in st.session_state."""
    if get_job():
        return
    st.session_state.open_answer = None
    st.session_state.job = {
        "question": question,
        "database": database["name"],
        "future": workers.submit(find_answer, question, database["schema"], database["path"]),
    }


def get_job():
    """Return the question that is still being answered, or None."""
    return st.session_state.get("job")


def collect_answer():
    """If the work is finished, move the answer to the history. app.py calls this on every page."""
    job = get_job()
    if job and job["future"].done():
        st.session_state.job = None
        session.add_answer(job["future"].result(), job["database"])


def find_answer(question, tables, db_path):
    """This runs in the background, so it must not use Streamlit."""
    try:
        return answer_question(question, tables, db_path)
    except Exception:
        logger.exception("Could not answer the question")
        return Answer(question, error="Something went wrong. Please try again or rephrase your question.")


# ---------- The AI model ----------

@lru_cache(maxsize=1)  # only the first visit starts it
def prepare_model():
    workers.submit(load_and_practise)


def load_and_practise():
    """Load the model and let it read the demo database, so the first question is faster."""
    try:
        tables = read_schema(config.DEMO_DB_PATH)
        generate_sql(demo.SAMPLE_QUESTIONS[0], tables)
    except Exception:
        logger.exception("Could not prepare the AI model. The first question will load it instead.")