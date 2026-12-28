"""Database page: the upload box, the database in use, and the list of databases."""

import logging

import streamlit as st

import config
from modules import auth, demo, session, ui
from modules.upload_handler import UploadError

logger = logging.getLogger(__name__)


# ---------- The database in use ----------

def get_greeting():
    first_name = auth.get_user()["name"].split(" ")[0]
    return f"Welcome, {first_name}" if first_name else "Welcome"


def show_welcome():
    """Shown only if there is no database at all, because the demo file is missing."""
    ui.show_hero(
        get_greeting(),
        "Open a SQLite database to begin. You can then explore its tables and ask questions about it.",
    )


def show_database_in_use(database):
    if database["is_demo"]:
        ui.show_database_label("Demo Database")
        text = f"{get_greeting()}. This database is ready to explore. Nothing can change it."
    else:
        ui.show_database_label("Uploaded Database")
        text = "You uploaded this file. It is read-only here, so nothing can change your data."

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
    with st.container(horizontal=True):
        if st.button("Ask a question", type="primary", icon=":material/forum:"):
            st.switch_page("views/ask.py")
        if st.button("Explore the schema", icon=":material/account_tree:"):
            st.switch_page("views/schema.py")


# ---------- The list of databases ----------

def show_built_in_row(database, in_use):
    with st.container(border=True):
        left, right = st.columns([3, 1], vertical_alignment="center")
        with left:
            ui.show_row(database["name"], "Built in, so you can ask questions without uploading", "menu_book")
        with right:
            show_use_button(database, in_use)
    ui.show_disclaimer(demo.DISCLAIMER)


def show_uploaded_row(database, in_use):
    with st.container(border=True):
        left, right = st.columns([3, 1], vertical_alignment="center")
        with left:
            ui.show_row(database["name"], "Uploaded by you", "upload_file")
        with right:
            show_use_button(database, in_use)
            st.button(
                "Delete this db file",
                key="delete_file",
                icon=":material/delete:",
                on_click=session.delete_uploaded_database,
                width="stretch",
            )
    st.caption(
        "Deleting removes the file from this app only. The original stays on your computer. "
        "To upload a different file, delete this one first."
    )


def show_use_button(database, in_use):
    """Questions go to one database at a time, so only one row can be in use."""
    if in_use:
        st.markdown(":material/check_circle: **Used in answers**", text_alignment="center")
        return
    st.button(
        "Use in answers",
        key="use_demo_file" if database["is_demo"] else "use_uploaded_file",
        on_click=session.use_database,
        args=(database,),
        width="stretch",
    )


# ---------- Upload ----------

def show_upload():
    st.subheader("Upload your db file here")
    uploaded_file = st.file_uploader(
        "SQLite file (.db, .sqlite or .sqlite3)",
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


# ---------- The page ----------

database_in_use = session.get_database()
built_in = session.get_demo_database()
uploaded = session.get_uploaded_database()

if not uploaded:
    show_upload()

if database_in_use:
    show_database_in_use(database_in_use)
else:
    show_welcome()

st.subheader("Databases")
if built_in:
    show_built_in_row(built_in, in_use=database_in_use["is_demo"])
if uploaded:
    show_uploaded_row(uploaded, in_use=not database_in_use["is_demo"])