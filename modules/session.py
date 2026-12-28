"""What the app remembers while you use it: the open database and the answers."""

import time

import streamlit as st

import config
from modules.demo import load_demo
from modules.schema_reader import read_schema
from modules.upload_handler import save_upload


# ---------- The open database ----------

def delete_database(database):
    """Delete the temporary file. Streamlit calls this for us (see below)."""
    database["folder"].cleanup()


# Streamlit runs the page again on every click. The cache makes sure each
# upload is checked and read only once.
#   scope="session"  -> every visitor has their own cache, emptied when they leave
#   max_entries=1    -> a new upload replaces the old one
#   on_release       -> called when a database leaves the cache
# The "_" in _uploaded_file tells Streamlit to compare only file_id.
@st.cache_resource(scope="session", max_entries=1, on_release=delete_database, show_spinner="Reading your database...")
def load_database(file_id, _uploaded_file):
    folder, db_path = save_upload(_uploaded_file.name, _uploaded_file.getvalue())
    try:
        schema = read_schema(db_path)
    except Exception:
        folder.cleanup()
        raise
    return {"name": _uploaded_file.name, "folder": folder, "path": db_path, "schema": schema, "is_demo": False}


def open_database(uploaded_file):
    """Check the file, then remember it for every page. Raises UploadError if it is not valid."""
    load_database(uploaded_file.file_id, uploaded_file)
    st.session_state.uploaded_file = uploaded_file
    st.session_state.use_demo = False
    st.session_state.open_answer = None


def get_uploaded_database():
    """Return the user's own database, or None."""
    uploaded_file = st.session_state.get("uploaded_file")
    return load_database(uploaded_file.file_id, uploaded_file) if uploaded_file else None


def get_demo_database():
    """Return the built-in database, or None if its file is missing."""
    return load_demo() if config.DEMO_DB_PATH.exists() else None


def get_database():
    """Return the database in use: the uploaded one, unless the user chose the built-in one."""
    if st.session_state.get("use_demo"):
        return get_demo_database()
    return get_uploaded_database() or get_demo_database()


def use_database(database):
    """Choose which of the two databases the other pages work with."""
    st.session_state.use_demo = database["is_demo"]
    st.session_state.open_answer = None


def delete_uploaded_database():
    """Delete the app's copy of the uploaded file. The built-in database is then in use again."""
    load_database.clear()  # this also deletes the temporary file
    st.session_state.use_demo = False
    st.session_state.uploaded_file = None
    st.session_state.open_answer = None


# ---------- Answers ----------

def get_history():
    """Return the answers, newest first. saved_history.py keeps them in the browser."""
    return st.session_state.get("history", [])


def add_answer(answer, database_name):
    answer.database = database_name
    answer.asked_at = time.time()
    st.session_state.history = [answer, *get_history()][: config.HISTORY_LIMIT]
    st.session_state.open_answer = answer


def add_saved_answers(answers):
    """Put the answers from earlier visits below the ones from this visit."""
    st.session_state.history = [*get_history(), *answers][: config.HISTORY_LIMIT]


def clear_history():
    st.session_state.history = []
    st.session_state.open_answer = None
    st.session_state.history_cleared_at = time.time()


def get_cleared_at():
    return st.session_state.get("history_cleared_at", 0)


def get_open_answer():
    return st.session_state.get("open_answer")


def choose_answer(answer):
    """Choose the answer that the Ask page shows next."""
    st.session_state.open_answer = answer