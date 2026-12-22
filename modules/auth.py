"""Google sign-in. Nothing else in the app opens until this succeeds."""

import streamlit as st
from streamlit.errors import StreamlitSecretNotFoundError


def read_secret(section):
    """Return one section of .streamlit/secrets.toml, or None if it is missing."""
    try:
        return st.secrets.get(section)
    except StreamlitSecretNotFoundError:  # there is no secrets.toml yet
        return None


def is_sign_in_ready():
    """True when the Google keys have been added."""
    return read_secret("auth") is not None


def is_signed_in():
    # Without keys nobody can sign in, so the app stays locked.
    return is_sign_in_ready() and st.user.is_logged_in


def get_user():
    """Return the signed-in user's details. Google supplies them, not the user."""
    return {
        "name": st.user.get("name") or "",
        "email": st.user.get("email") or "",
        "signed_in_at": st.user.get("iat"),  # seconds since 1970, set by Google
    }