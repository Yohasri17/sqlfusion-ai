"""SQLFusion AI: the starting point. Run it with:  streamlit run app.py

This file checks the sign-in and builds the menu. Each page is in the views folder.
Do not rename it to "pages": Streamlit can open files in a folder with that name
without running this file first, and that would skip the sign-in.
"""

import logging

import streamlit as st

import config
from modules import auth, background, saved_history, session, ui
from modules.user_log import save_sign_in_in_background

logger = logging.getLogger(__name__)

PAGES = [
    st.Page("views/database.py", title="Database", default=True),
    st.Page("views/schema.py", title="Schema"),
    st.Page("views/ask.py", title="Ask"),
    st.Page("views/history.py", title="History"),
]
# Left out of the main menu, because show_sidebar() puts it at the bottom.
ACCOUNT = st.Page("views/account.py", title="Account", visibility="hidden")


def main():
    st.set_page_config(page_title=config.APP_TITLE, page_icon=str(ui.LOGO_PATH), layout="wide")
    ui.load_style()
    background.prepare_model()  # starts now, so the model is ready sooner

    if not auth.is_signed_in():
        st.navigation([*PAGES, ACCOUNT], position="hidden")  # no menu, and no page is run
        show_sign_in()
        return

    record_sign_in()
    background.collect_answer()
    page = st.navigation([*PAGES, ACCOUNT])
    start_on_first_page(page)
    show_sidebar()
    page.run()
    saved_history.sync_history()


def start_on_first_page(page):
    """A refresh starts a new visit without the uploaded file, so begin on the Database page."""
    if "visit_started" in st.session_state:
        return
    st.session_state.visit_started = True
    if page != PAGES[0]:
        st.switch_page(PAGES[0])


def show_sign_in():
    ui.show_brand()
    left, right = st.columns([5, 7], gap="large", vertical_alignment="center")
    with left:
        ui.show_hero(
            "Conversational analytics for your database",
            "Upload a SQLite file and type a question. You get the answer, the SQL behind it and a short explanation.",
        )
        ready = auth.is_sign_in_ready()
        st.button("Continue with Google", type="primary", icon=":material/arrow_forward:", on_click=st.login, disabled=not ready)
        if ready:
            st.caption("We save your name, email and sign-in time for the app's owner. We never see your password.")
        else:
            st.warning("Google sign-in is not set up yet. Run `python setup_secrets.py`, then restart the app.")
    with right:
        ui.show_example()


def show_sidebar():
    st.logo(ui.LOGO_PATH, size="large")
    with st.sidebar:
        database = session.get_database()
        label = "Uploaded database" if database and not database["is_demo"] else "Demo database"
        ui.show_side_note(label, database["name"] if database else "None yet")
        with st.container(key="account"):
            st.page_link(ACCOUNT)


def record_sign_in():
    """Save the sign-in to the owner's Google Sheet, once per visit."""
    if "sign_in_recorded" in st.session_state:
        return
    st.session_state.sign_in_recorded = True

    sheet = auth.read_secret("users_sheet")
    robot_key = auth.read_secret("service_account")
    if sheet and robot_key:
        save_sign_in_in_background(auth.get_user(), dict(robot_key), sheet["id"])
    else:
        logger.warning("The Google Sheet is not set up, so this sign-in was not saved")


main()