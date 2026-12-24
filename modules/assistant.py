"""The one place where the web page talks to the AI."""

import logging
from dataclasses import dataclass

import pandas as pd
from sqlglot.errors import ParseError

import config
from modules.errors import CannotAnswerError, QueryFailedError
from modules.explainer import explain_sql
from modules.query_runner import run_query
from modules.sql_generator import correct_sql, generate_sql
from modules.sql_validator import check_sql

logger = logging.getLogger(__name__)

MODEL_READY = True  # the page shows the question box when this is True


@dataclass
class Answer:
    """What the page shows for one question. Empty parts are not shown."""

    question: str
    sql: str = ""
    result: pd.DataFrame | None = None
    explanation: str = ""
    error: str = "" 
    database: str = ""  # the name of the database that was asked
    asked_at: float = 0  # seconds since 1970


def answer_question(question, tables, db_path):
    """Write the SQL, check it, run it and explain it."""
    try:
        sql, result, has_more = get_result(question, tables, db_path)
    except CannotAnswerError as error:
        return Answer(question, error=str(error))
    except QueryFailedError as error:
        logger.warning("The corrected SQL failed too: %s", error)
        return Answer(question, error="I could not write a working query for that. Please rephrase your question.")

    explanation = get_explanation(question, sql, tables)
    if has_more:
        explanation += f"\n\nOnly the first {config.MAX_RESULT_ROWS:,} rows are shown."
    return Answer(question, sql, result, explanation)


def run_sql(sql, tables, db_path, title=""):
    """Check and run SQL that the user wrote. The AI model is not used."""
    title = title or shorten(sql)
    try:
        sql, result, has_more = check_and_run(sql, tables, db_path)
    except (CannotAnswerError, QueryFailedError) as error:
        return Answer(title, sql=sql, error=describe_error(error))
    note = f"Only the first {config.MAX_RESULT_ROWS:,} rows are shown." if has_more else ""
    return Answer(title, sql, result, note)


def describe_error(error):
    """SQLGlot's own syntax messages are too technical for the page, so say only where the mistake is."""
    cause = error.__cause__
    if isinstance(cause, ParseError) and cause.errors:
        mistake = cause.errors[0]
        return f"There is a syntax mistake on line {mistake['line']}, near '{mistake['highlight']}'."
    return str(error)


def shorten(sql):
    """One short line, used as the title in the history."""
    line = " ".join(sql.split())
    return line if len(line) <= 80 else line[:77] + "..."


def get_result(question, tables, db_path):
    sql = generate_sql(question, tables)
    try:
        return check_and_run(sql, tables, db_path)
    except QueryFailedError as error:
        # One more chance: show the model its mistake.
        sql = correct_sql(question, tables, sql, str(error))
        return check_and_run(sql, tables, db_path)


def check_and_run(sql, tables, db_path):
    sql = check_sql(sql, tables)
    result, has_more = run_query(db_path, sql)
    return sql, result, has_more


def get_explanation(question, sql, tables):
    """If this fails, the user still gets the result."""
    try:
        return explain_sql(question, sql, tables)
    except Exception:
        logger.exception("Could not explain the SQL")
        return ""