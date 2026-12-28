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

def show_databases(databases, database_in_use):
    """One radio button for each database, because questions go to one database at a time."""
    # The upload box and the Delete button also change the database in use, so set the choice each time.
    st.session_state.database_choice = databases.index(database_in_use)
    with st.container(key="databases"):
        st.radio(
            "Use in answers",
            range(len(databases)),
            key="database_choice",
            format_func=lambda number: get_choice_name(databases[number]),
            captions=[get_choice_text(database) for database in databases],
            on_change=change_database,
            args=(databases,),
        )


def get_choice_name(database):
    icon = "menu_book" if database["is_demo"] else "upload_file"
    return f":material/{icon}: {ui.escape_markdown(database['name'])}"


def get_choice_text(database):
    return "Built in, so you can ask questions without uploading" if database["is_demo"] else "Uploaded by you"


def change_database(databases):
    session.use_database(databases[st.session_state.database_choice])


# ---------- Upload ----------

def show_upload(uploaded):
    """The box is off while a file is uploaded, until the person deletes or replaces that file."""
    replacing = st.session_state.get("replacing_file", False)
    st.subheader("Upload your db file here")
    # A new key empties the box after each upload, so it is ready for the next file.
    upload_number = st.session_state.get("upload_number", 0)
    uploaded_file = st.file_uploader(
        "SQLite file (.db, .sqlite or .sqlite3)",
        key=f"upload_{upload_number}",
        type=config.ALLOWED_EXTENSIONS,
        help=f"From 1 KB to {config.MAX_FILE_MB} MB.",
        disabled=bool(uploaded) and not replacing,
    )
    if uploaded_file and open_file(uploaded_file):
        st.session_state.upload_number = upload_number + 1
        st.session_state.replacing_file = False
        st.rerun()  # draws the page again, now with the new database open

    if not uploaded:
        st.caption("You can upload 1 file at a time. This is a public prototype, so please do not upload confidential data.")
    elif replacing:
        ui.show_workspace_note(f"Choose the new file in the box above. It will replace {uploaded['name']}.")
        st.button("Cancel, keep my file", key="cancel_replace", on_click=set_replacing, args=(False,))
    else:
        ui.show_workspace_note(
            f"{uploaded['name']} is uploaded. You can upload 1 file at a time, so the box is off now. "
            "To use another file, replace this one or delete it."
        )
        with st.container(horizontal=True):
            st.button(
                "Replace this file", key="replace_file", icon=":material/swap_horiz:", on_click=set_replacing, args=(True,)
            )
            st.button(
                "Delete this db file", key="delete_file", icon=":material/delete:", on_click=session.delete_uploaded_database
            )
        st.caption("Deleting removes the file from this app only. The original stays on your computer.")


def set_replacing(replacing):
    st.session_state.replacing_file = replacing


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

show_upload(uploaded)

if database_in_use:
    show_database_in_use(database_in_use)
else:
    show_welcome()

databases = [database for database in (built_in, uploaded) if database]
if databases:
    st.subheader("Databases")
    show_databases(databases, database_in_use)
if built_in:
    ui.show_disclaimer(demo.DISCLAIMER)