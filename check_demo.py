"""Checks the demo database: every table can be read, and nothing can change it.

Run it with:  python check_demo.py
"""

import hashlib
import sqlite3

import config
from modules.assistant import run_sql
from modules.database import open_read_only
from modules.demo import SAMPLE_QUERIES
from modules.schema_reader import read_schema

CHANGES = [
    "DELETE FROM clients",
    "UPDATE clients SET city = 'x'",
    "INSERT INTO departments VALUES (99, 'x', 'x', 1)",
    "REPLACE INTO departments VALUES (1, 'x', 'x', 1)",
    "DROP TABLE clients",
    "ALTER TABLE clients RENAME TO customers",
    "CREATE TABLE extra (id INTEGER)",
]


def get_fingerprint():
    return hashlib.sha256(config.DEMO_DB_PATH.read_bytes()).hexdigest()


def is_blocked_by_app(sql, tables):
    return bool(run_sql(sql, tables, config.DEMO_DB_PATH).error)


def is_blocked_by_connection(sql):
    """Skip the app's own checks, and ask the read-only connection directly."""
    with open_read_only(config.DEMO_DB_PATH) as connection:
        try:
            connection.execute(sql)
            connection.commit()
        except sqlite3.OperationalError:
            return True
    return False


def main():
    before = get_fingerprint()
    tables = read_schema(config.DEMO_DB_PATH)
    print(f"{len(tables)} tables")
    for table in tables:
        answer = run_sql(f'SELECT COUNT(*) FROM "{table.name}"', tables, config.DEMO_DB_PATH)
        print(f"  {table.name}: {answer.result.iat[0, 0]} rows")

    for title, sql in SAMPLE_QUERIES.items():
        answer = run_sql(sql, tables, config.DEMO_DB_PATH)
        print("PASS" if not answer.error and len(answer.result) else "FAIL", title)

    for sql in CHANGES:
        blocked = is_blocked_by_app(sql, tables) and is_blocked_by_connection(sql)
        print("PASS blocked" if blocked else "FAIL not blocked", sql)

    print("PASS the file is unchanged" if get_fingerprint() == before else "FAIL the file changed")


if __name__ == "__main__":
    main()