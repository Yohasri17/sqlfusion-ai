"""Database page: the demo database, the user's own open file, and the upload box."""

import logging

import streamlit as st

import config
from modules import auth, demo, session, ui
from modules.upload_handler import UploadError

logger = logging.getLogger(__name__)


def show_welcome():
    """Shown only if the demo file is missing."""
    ui.show_hero(
        get_greeting(),
        "Open a SQLite database to begin. You can then explore its tables and ask questions about it.",
    )


def get_greeting():
    first_name = auth.get_user()["name"].split(" ")[0]
    return f"Welcome, {first_name}" if first_name else "Welcome"


def show_demo(database):
    ui.show_database_label("Demo Database")
    show_summary(database, f"{get_greeting()}. This database is ready to explore. Nothing can change it.")
    ui.show_disclaimer(demo.DISCLAIMER)
    with st.container(horizontal=True):
        show_open_buttons()


def show_upload():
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


def show_summary(database, text):
    columns = [column for table in database["schema"] for column in table.columns]
    ui.show_hero(
        database["name"],
        text,
        {
            "tables": len(database["schema"]),
            "columns": len(columns),
            "linked columns": sum(bool(column.links_to) for column in columns),
        },
    )


def show_open_buttons():
    if st.button("Ask a question", type="primary", icon=":material/forum:"):
        st.switch_page("views/ask.py")
    if st.button("Explore the schema", icon=":material/account_tree:"):
        st.switch_page("views/schema.py")


def show_own_database(database):
    ui.show_database_label("Your Database")
    show_summary(database, "Open and ready. It is read-only here, so nothing can change your data.")
    st.space("small")
    with st.container(horizontal=True):
        show_open_buttons()
        st.button("Close this database", type="tertiary", icon=":material/close:", on_click=session.close_database)
    st.caption("When you close it, the demo database opens again. The two are never mixed.")


open_now = session.get_database()
if open_now and not open_now["is_demo"]:
    show_own_database(open_now)
else:
    if open_now:
        show_demo(open_now)
    else:
        show_welcome()
    st.space("small")
    show_upload()