"""Reads the structure of a database: tables, columns, types, keys and links."""

from dataclasses import dataclass

from modules.database import open_read_only


@dataclass
class Column:
    name: str
    data_type: str
    is_primary_key: bool
    links_to: str = ""  # for example "customers.id" when this is a foreign key


@dataclass
class Table:
    name: str
    columns: list[Column]


def read_schema(db_path):
    """Return a list with one Table for each table in the database."""
    with open_read_only(db_path) as connection:
        # Names that start with "sqlite_" are SQLite's own internal tables.
        rows = connection.execute(
            "SELECT name FROM sqlite_master "
            "WHERE type = 'table' AND name NOT LIKE 'sqlite~_%' ESCAPE '~' "
            "ORDER BY name"
        ).fetchall()
        return [Table(name, read_columns(connection, name)) for (name,) in rows]


def read_columns(connection, table_name):
    links = read_links(connection, table_name)
    # pk is 0 for normal columns. hidden = 1 marks internal columns.
    rows = connection.execute(
        "SELECT name, type, pk FROM pragma_table_xinfo(?) WHERE hidden != 1",
        (table_name,),
    ).fetchall()
    return [
        Column(name, data_type or "not set", pk > 0, links.get(name.lower(), ""))
        for name, data_type, pk in rows
    ]


def read_links(connection, table_name):
    """Return foreign keys, for example {"customer_id": "customers.id"}."""
    rows = connection.execute(
        'SELECT "from", "table", "to", seq FROM pragma_foreign_key_list(?)',
        (table_name,),
    ).fetchall()

    links = {}
    for column, other_table, other_column, position in rows:
        if other_column is None:
            # No column was named, so SQLite uses the other table's primary key.
            other_column = find_primary_key(connection, other_table, position)
        # A column can have more than one foreign key, so join them with a comma.
        target = f"{other_table}.{other_column}"
        key = column.lower()
        links[key] = f"{links[key]}, {target}" if key in links else target
    return links


def find_primary_key(connection, table_name, position):
    row = connection.execute(
        "SELECT name FROM pragma_table_info(?) WHERE pk = ?",
        (table_name, position + 1),
    ).fetchone()
    return row[0] if row else "?"