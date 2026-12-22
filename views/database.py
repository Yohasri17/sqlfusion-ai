"""Database page: upload a file, or see the one that is open."""

import logging

import streamlit as st

import config
from modules import auth, session, ui
from modules.upload_handler import UploadError

logger = logging.getLogger(__name__)


def show_upload():
    first_name = auth.get_user()["name"].split(" ")[0]
    ui.show_hero(
        f"Welcome, {first_name}" if first_name else "Welcome",
        "Open a SQLite database to begin. You can then explore its tables and ask questions about it.",
    )
    st.space("small")
    uploaded_file = st.file_uploader(
        "Upload a SQLite file",
        type=config.ALLOWED_EXTENSIONS,
        help=f"From 1 KB to {config.MAX_FILE_MB} MB.",
    )
    st.caption("This is a public prototype. Please do not upload confidential data.")

    if uploaded_file and open_file(uploaded_file):
        st.rerun()  # draws the page again, now with the database open


def open_file(uploaded_file):
    """Return True if the file was opened. Otherwise show what went wrong."""
    try:
        session.open_database(uploaded_file)
        return True
    except UploadError as error:
        st.error(str(error))
    except Exception:
        logger.exception("Could not read the uploaded database")
        st.error("This database could not be read. Please try another file.")
    return False


def show_open_database(database):
    columns = [column for table in database["schema"] for column in table.columns]
    ui.show_hero(
        database["name"],
        "Open and ready. It is read-only here, so nothing can change your data.",
        {
            "tables": len(database["schema"]),
            "columns": len(columns),
            "linked columns": sum(bool(column.links_to) for column in columns),
        },
    )
    st.space("small")
    with st.container(horizontal=True):
        if st.button("Ask a question", type="primary", icon=":material/forum:"):
            st.switch_page("views/ask.py")
        if st.button("Explore the schema", icon=":material/account_tree:"):
            st.switch_page("views/schema.py")
        st.button("Close this database", type="tertiary", icon=":material/close:", on_click=session.close_database)


open_now = session.get_database()
if open_now:
    show_open_database(open_now)
else:
    show_upload()