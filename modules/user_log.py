"""Saves each sign-in (name, email, time) to your private Google Sheet."""

import logging
import threading
from datetime import datetime
from zoneinfo import ZoneInfo

import gspread

import config

logger = logging.getLogger(__name__)

HEADINGS = ["Name", "Email", "Signed in at"]
SHEETS_ONLY = ["https://www.googleapis.com/auth/spreadsheets"]

# Only one save runs at a time, so two open tabs cannot add the same row twice.
save_lock = threading.Lock()


def save_sign_in_in_background(user, robot_key, sheet_id):
    """Save without making the user wait for Google Sheets."""
    threading.Thread(target=save_sign_in, args=(user, robot_key, sheet_id), daemon=True).start()


def save_sign_in(user, robot_key, sheet_id):
    """Add one row. If the sheet cannot be reached, log it and let the app carry on."""
    try:
        with save_lock:
            add_row(open_sheet(robot_key, sheet_id), make_row(user))
    except Exception:
        logger.exception("Could not save this sign-in to the Google Sheet")


def open_sheet(robot_key, sheet_id):
    client = gspread.service_account_from_dict(robot_key, scopes=SHEETS_ONLY)
    client.set_timeout(15)
    return client.open_by_key(sheet_id).sheet1


def make_row(user):
    time = datetime.fromtimestamp(user["signed_in_at"], ZoneInfo(config.TIMEZONE))
    return [user["name"], user["email"], time.strftime("%Y-%m-%d %H:%M:%S")]


def add_row(sheet, row):
    saved_rows = sheet.get_all_values()
    if not any(saved_rows):  # gspread returns [[]] for an empty sheet
        sheet.append_row(HEADINGS)
    # Refreshing the page is not a new sign-in, so skip a row that is already there.
    if row not in saved_rows:
        sheet.append_row(row)
