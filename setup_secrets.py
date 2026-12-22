"""Builds .streamlit/secrets.toml from the two key files you download from Google.

Run it once:  python setup_secrets.py
It never prints your keys.
"""

import json
import re
import secrets
from pathlib import Path

SECRETS_PATH = Path(__file__).parent / ".streamlit" / "secrets.toml"
LOCAL_REDIRECT = "http://localhost:8501/oauth2callback"
GOOGLE_SETTINGS = "https://accounts.google.com/.well-known/openid-configuration"


def main():
    if SECRETS_PATH.exists() and input("secrets.toml already exists. Replace it? (y/n) ").strip().lower() != "y":
        print("Nothing changed.")
        return

    sign_in_file = ask_for_file("Path of the sign-in file (client_secret_....json): ")
    robot_file = ask_for_file("Path of the service account file (.json): ")
    sheet_link = input("Link of your Google Sheet: ")

    try:
        text = build_secrets(read_json(sign_in_file), read_json(robot_file), sheet_link)
    except ValueError as error:
        print(f"Stopped: {error}")
        return

    SECRETS_PATH.parent.mkdir(exist_ok=True)
    SECRETS_PATH.touch()
    SECRETS_PATH.chmod(0o600)  # only you can read this file
    SECRETS_PATH.write_text(text)
    print("Saved .streamlit/secrets.toml")
    print(f"Share your Google Sheet, as Editor, with: {read_json(robot_file)['client_email']}")


def ask_for_file(question):
    while True:
        # Dragging a file into the terminal adds quotes around its path.
        path = Path(input(question).strip().strip("'\"")).expanduser()
        if path.is_file():
            return path
        print("That file was not found. Please try again.")


def read_json(path):
    try:
        return json.loads(path.read_text())
    except (json.JSONDecodeError, UnicodeDecodeError) as error:
        raise ValueError(f"{path.name} is not a JSON file.") from error


def build_secrets(sign_in_key, robot_key, sheet_link):
    """Return the text of secrets.toml. Raises ValueError if something is wrong."""
    if "web" not in sign_in_key:
        raise ValueError("the first file is not a 'Web application' sign-in file.")
    if robot_key.get("type") != "service_account":
        raise ValueError("the second file is not a service account key.")
    if LOCAL_REDIRECT not in sign_in_key["web"].get("redirect_uris", []):
        raise ValueError(f"create a new sign-in client with {LOCAL_REDIRECT} as its redirect URI, and use its file.")
    sheet_id = re.search(r"/spreadsheets/d/([\w-]+)", sheet_link)
    if sheet_id is None:
        raise ValueError("that is not a Google Sheet link.")

    auth = {
        "redirect_uri": LOCAL_REDIRECT,
        "cookie_secret": secrets.token_hex(32),
        "client_id": sign_in_key["web"]["client_id"],
        "client_secret": sign_in_key["web"]["client_secret"],
        "server_metadata_url": GOOGLE_SETTINGS,
    }
    return "\n".join([
        write_section("auth", auth),
        write_section("users_sheet", {"id": sheet_id.group(1)}),
        write_section("service_account", robot_key),
    ])


def write_section(name, values):
    # json.dumps adds the quotes and escapes, which TOML reads the same way.
    lines = [f"{key} = {json.dumps(value)}" for key, value in values.items()]
    return "\n".join([f"[{name}]", *lines, ""])


if __name__ == "__main__":
    main()
