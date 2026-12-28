"""Draws the tables and their links as a map, in Graphviz's DOT language."""

from html import escape

MAX_TABLES = 25  # a bigger map is too small to read
MAX_COLUMNS = 12  # per table
SMALL_DATABASE = 6  # with more tables than this, the map shows only the columns that link them


def build_map(tables):
    """Return DOT text: one box for each table, one line for each link."""
    keys_only = len(tables) > SMALL_DATABASE
    boxes = [draw_table(number, table, keys_only) for number, table in enumerate(tables)]
    return f"""digraph {{
        graph [rankdir=LR, bgcolor=transparent, nodesep=0.4, ranksep=1.1]
        node [shape=plain, fontname="Arial", fontsize=12, fontcolor="#2F0F1B"]
        edge [color="#7A1D33", penwidth=1.6, arrowsize=0.8]
        {" ".join(boxes)}
        {" ".join(draw_links(tables))}
    }}"""


def clean(text):
    """Stop unusual names from being read as HTML or as Graphviz commands."""
    return escape(text).replace("\\", "&#92;")


def draw_table(number, table, keys_only):
    columns = table.columns
    if keys_only:
        columns = [column for column in columns if column.is_primary_key or column.links_to]
    columns = columns[:MAX_COLUMNS]

    rows = [
        f'<TR><TD BGCOLOR="#4A1B30" ALIGN="LEFT" COLSPAN="2">'
        f'<FONT COLOR="white"><B>{clean(table.name)}</B></FONT></TD></TR>'
    ]
    for column in columns:
        name = clean(column.name)
        if column.is_primary_key:
            name = f"<B>{name}</B>"
        rows.append(
            f'<TR><TD ALIGN="LEFT">{name}</TD>'
            f'<TD ALIGN="LEFT"><FONT COLOR="#54263A">{clean(column.data_type)}</FONT></TD></TR>'
        )
    hidden = len(table.columns) - len(columns)
    if hidden > 0:
        rows.append(f'<TR><TD ALIGN="LEFT" COLSPAN="2">and {hidden} more</TD></TR>')

    return (
        f't{number} [label=<<TABLE BORDER="0" CELLBORDER="1" CELLSPACING="0" CELLPADDING="7" '
        f'COLOR="#CFA29F" BGCOLOR="#FFF6F1">{"".join(rows)}</TABLE>>]'
    )


def draw_links(tables):
    # Finds a table's number from a link such as "customers.id".
    table_numbers = {
        f"{table.name}.{column.name}".lower(): number
        for number, table in enumerate(tables)
        for column in table.columns
    }
    links = set()
    for number, table in enumerate(tables):
        for column in table.columns:
            for target in column.links_to.split(", "):
                if target.lower() in table_numbers:
                    links.add(f"t{number} -> t{table_numbers[target.lower()]}")
    return sorted(links)