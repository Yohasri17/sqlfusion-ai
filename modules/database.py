"""Opens an uploaded SQLite file safely. Every other module connects through here."""

import sqlite3
from contextlib import closing
from pathlib import Path


def open_read_only(db_path):
    """Open the database so that nothing can change it.

    Use it in a "with" block, which also closes the connection:
        with open_read_only(path) as connection:
            ...
    """
    # mode=ro      -> SQLite refuses every write
    # immutable=1  -> SQLite creates no extra files beside the database
    address = Path(db_path).resolve().as_uri() + "?mode=ro&immutable=1"
    connection = sqlite3.connect(address, uri=True)

    # The file comes from a stranger, so do not trust functions hidden in its schema.
    connection.execute("PRAGMA trusted_schema = OFF")
    return closing(connection)