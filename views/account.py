"""Account page: who is signed in, and sign out."""

import streamlit as st

from modules import auth, ui
from modules.user_log import make_row

name, email, signed_in_at = make_row(auth.get_user())

ui.show_page_title("Account", "You are signed in with Google. The app's owner can see the details below.")
ui.show_details({"Name": name, "Email": email, "Signed in at": signed_in_at})
st.space("small")
st.button("Sign out", icon=":material/logout:", on_click=st.logout)