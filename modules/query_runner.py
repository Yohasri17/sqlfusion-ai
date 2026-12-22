"""Runs approved SQL, with limits on what it may do, how long it takes and how much it returns."""

import sqlite3
import time

import pandas as pd

import config
from modules.database import open_read_only
from modules.errors import CannotAnswerError, QueryFailedError

# The only things a query may do. SQLite refuses everything else.
ALLOWED_ACTIONS = {
    sqlite3.SQLITE_SELECT,
    sqlite3.SQLITE_READ,
    sqlite3.SQLITE_FUNCTION,
    sqlite3.SQLITE_RECURSIVE,
}


def run_query(db_path, sql):
    """Return (result table, True if there were more rows than the limit)."""
    with open_read_only(db_path) as connection:
        set_limits(connection)
        try:
            cursor = connection.execute(sql)
            rows = cursor.fetchmany(config.MAX_RESULT_ROWS + 1)  # one extra shows there are more
        except sqlite3.Error as error:
            if "interrupted" in str(error):
                raise CannotAnswerError("This question took too long. Please ask for something narrower.") from error
            raise QueryFailedError(f"SQLite error: {error}") from error

    columns = make_unique([column[0] for column in cursor.description])
    rows = [[clean_value(value) for value in row] for row in rows]
    table = pd.DataFrame(rows[: config.MAX_RESULT_ROWS], columns=columns, dtype=object)
    return table, len(rows) > config.MAX_RESULT_ROWS


def set_limits(connection):
    connection.set_authorizer(
        lambda action, *details: sqlite3.SQLITE_OK if action in ALLOWED_ACTIONS else sqlite3.SQLITE_DENY
    )
    connection.setlimit(sqlite3.SQLITE_LIMIT_LENGTH, config.MAX_VALUE_BYTES)
    # Without this, SQLite treats a misspelled "column" as plain text and gives a wrong answer.
    connection.setconfig(sqlite3.SQLITE_DBCONFIG_DQS_DML, False)
    connection.text_factory = lambda text: text.decode(errors="replace")

    # SQLite calls this function again and again while it works. True means "stop".
    deadline = time.monotonic() + config.QUERY_TIMEOUT_SECONDS
    connection.set_progress_handler(lambda: time.monotonic() > deadline, 10_000)


def make_unique(names):
    """The page cannot show two columns with the same name, so number the repeats."""
    result = []
    for name in names:
        new_name, number = name, 2
        while new_name in result:
            new_name = f"{name} ({number})"
            number += 1
        result.append(new_name)
    return result


def clean_value(value):
    return "(binary data)" if isinstance(value, bytes) else value
