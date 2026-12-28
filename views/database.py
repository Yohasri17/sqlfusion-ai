"""Database page: the upload box, the database in use, and the list of databases."""

import logging
from html import escape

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

def show_database_row(database, in_use, other):
    """One database, with an on/off switch on the right. other is the second database, or None."""
    kind = "built_in" if database["is_demo"] else "uploaded"
    icon = "menu_book" if database["is_demo"] else "upload_file"
    text = "Built in, so you can ask questions without uploading" if database["is_demo"] else "Uploaded by you"
    # Uploading and deleting also change the database in use, so set the switch each time.
    st.session_state[f"use_{kind}"] = in_use
    with st.container(key=f"database_row_{kind}"):
        left, right = st.columns([4, 1], vertical_alignment="center")
        with left:
            st.html(
                f'<p class="label row-title">{ui.icon(icon)}{escape(database["name"])}</p>'
                f'<p class="row-text">{escape(text)}</p>'
            )
        with right:
            st.toggle(
                "Use in answers",
                key=f"use_{kind}",
                disabled=other is None,  # one database must always be on
                on_change=switch_database,
                args=(kind, database, other),
            )


def switch_database(kind, database, other):
    """Turning one switch on turns the other off. Turning it off turns the other on."""
    session.use_database(database if st.session_state[f"use_{kind}"] else other)


# ---------- Upload ----------

def show_upload(uploaded):
    """The box is off while a file is uploaded, until the person deletes or replaces that file."""
    replacing = st.session_state.get("replacing_file", False)
    st.subheader("Upload Your Database File")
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
                "Delete this database file", key="delete_file", icon=":material/delete:", on_click=session.delete_uploaded_database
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

st.subheader("Database files")
for database, other in ((uploaded, built_in), (built_in, uploaded)):
    if database:
        show_database_row(database, in_use=database["is_demo"] == database_in_use["is_demo"], other=other)
if built_in:
    ui.show_disclaimer(demo.DISCLAIMER)