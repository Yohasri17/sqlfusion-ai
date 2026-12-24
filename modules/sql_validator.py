"""Checks the SQL from the AI model or from the user before it may run."""

import sqlglot
from sqlglot import exp
from sqlglot.errors import SqlglotError

from modules.errors import CannotAnswerError, QueryFailedError


def check_sql(sql, tables):
    """Return the SQL if it is one SELECT query on known tables. Otherwise raise an error."""
    try:
        parsed = sqlglot.parse(sql, read="sqlite")
    except SqlglotError as error:
        raise QueryFailedError(f"Syntax error: {error}") from error

    # A comment after the last ";" is not a statement.
    statements = [s for s in parsed if s is not None and not isinstance(s, exp.Semicolon)]

    # A Query is a SELECT, including WITH and UNION. DELETE, DROP, PRAGMA and so on are not.
    if not all(isinstance(statement, exp.Query) for statement in statements):
        raise CannotAnswerError("Only SELECT queries can run here. The database is read-only, so nothing can change it.")
    if len(statements) != 1:
        raise QueryFailedError("Write exactly one query.")

    check_table_names(statements[0], tables)
    return sql.strip().rstrip(";")


def check_table_names(query, tables):
    known = {table.name.lower() for table in tables}
    # WITH creates temporary names inside the query. They count as tables too.
    known.update(cte.alias.lower() for cte in query.find_all(exp.CTE))

    for table in query.find_all(exp.Table):
        if table.name.lower() not in known:
            names = ", ".join(t.name for t in tables)
            raise QueryFailedError(f"There is no table named '{table.name}'. The tables are: {names}")