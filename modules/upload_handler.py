"""Checks an uploaded file and saves it as a temporary file."""

import sqlite3
import tempfile
from pathlib import Path

import config
from modules.database import open_read_only

# Every SQLite 3 file starts with exactly these 16 bytes.
SQLITE_SIGNATURE = b"SQLite format 3\x00"


class UploadError(Exception):
    """The file was rejected. The message is safe to show to the user."""


def save_upload(file_name, file_bytes):
    """Check the file and save it.

    Returns (folder, db_path). The temporary folder deletes itself when
    folder.cleanup() is called, or when nothing refers to it any more.
    Raises UploadError if any check fails.
    """
    check_extension(file_name)
    check_size(file_bytes)
    check_signature(file_bytes)

    # Never use the user's file name on disk: the folder gets a random name.
    folder = tempfile.TemporaryDirectory(prefix="sqlfusion_")
    db_path = Path(folder.name) / "database.db"
    db_path.write_bytes(file_bytes)

    try:
        check_database(db_path)
    except UploadError:
        folder.cleanup()
        raise
    return folder, db_path


def check_extension(file_name):
    extension = Path(file_name).suffix.lower().lstrip(".")
    if extension not in config.ALLOWED_EXTENSIONS:
        accepted = ", ".join("." + ext for ext in config.ALLOWED_EXTENSIONS)
        raise UploadError(f"This file type is not supported. Accepted types: {accepted}.")


def check_size(file_bytes):
    if len(file_bytes) < config.MIN_FILE_BYTES:
        raise UploadError("This file is too small to hold a table. The minimum size is 1 KB.")
    if len(file_bytes) > config.MAX_FILE_BYTES:
        raise UploadError(f"This file is too large. The maximum size is {config.MAX_FILE_MB} MB.")


def check_signature(file_bytes):
    if not file_bytes.startswith(SQLITE_SIGNATURE):
        raise UploadError("This is not a SQLite database, even though its name looks like one.")


def check_database(db_path):
    """Ask SQLite if the file is healthy, then check that it has a table."""
    try:
        with open_read_only(db_path) as connection:
            health = connection.execute("PRAGMA quick_check(1)").fetchone()[0]
            table_count = connection.execute(
                "SELECT COUNT(*) FROM sqlite_master "
                "WHERE type = 'table' AND name NOT LIKE 'sqlite~_%' ESCAPE '~'"
            ).fetchone()[0]
    except sqlite3.Error as error:
        raise UploadError("This database is damaged and cannot be read.") from error

    if health != "ok":
        raise UploadError("This database is damaged and cannot be read.")
    if table_count == 0:
        raise UploadError("This database has no tables.")