"""Schema page: the tables, their columns and how they connect."""

import pandas as pd
import streamlit as st

from modules import session, ui
from modules.schema_map import MAX_TABLES, build_map


def show_map(tables):
    if len(tables) > MAX_TABLES:
        st.info(f"The map shows up to {MAX_TABLES} tables. Open the Tables tab to see all {len(tables)}.")
        return
    st.graphviz_chart(build_map(tables), width="content")
    if any(column.links_to for table in tables for column in table.columns):
        st.caption("Bold names are primary keys. An arrow points to the table that a foreign key links to.")
    else:
        st.caption("Bold names are primary keys. This database declares no links between its tables.")


def show_columns(table):
    rows = [
        {
            "Column": column.name,
            "Type": column.data_type,
            "Primary key": "Yes" if column.is_primary_key else "",
            "Links to": column.links_to,
        }
        for column in table.columns
    ]
    st.dataframe(pd.DataFrame(rows), hide_index=True)


ui.show_page_title("Schema", "Every table in your database, and how the tables connect.")
database = session.get_database()

if database:
    tables = database["schema"]
    map_tab, tables_tab = st.tabs(["Map", "Tables"])
    with map_tab:
        show_map(tables)
    with tables_tab:
        chosen = st.selectbox("Table", range(len(tables)), format_func=lambda number: tables[number].name)
        show_columns(tables[chosen])
else:
    ui.show_empty("No database is open", "Open one, and its tables will appear here.")
    if st.button("Open a database", type="primary", icon=":material/database:"):
        st.switch_page("views/database.py")