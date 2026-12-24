"""Turns an English question into one SQL query, using the AI model."""

import re

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda

import config
from modules.ai_model import ask_model
from modules.errors import CannotAnswerError

# The schema comes first in every prompt, here and in explainer.py. The model remembers the
# start of its last prompt, so it does not have to read the same schema again each time.
RULES = """Schema:
{schema}

You write SQLite queries for this database.
Rules:
- Reply with one SELECT query and nothing else.
- Use only the tables and columns in the schema.
- If the schema cannot answer the question, reply only with: CANNOT_ANSWER"""

# Commands that change data are found too, so that sql_validator.py can refuse them.
SQL_START = r"\b(SELECT|WITH|INSERT|UPDATE|DELETE|REPLACE|CREATE|ALTER|DROP|PRAGMA|ATTACH)\b.*"

QUESTION = [("system", RULES), ("human", "{question}")]
CORRECTION = QUESTION + [
    ("ai", "{failed_sql}"),
    ("human", "That query failed. {problem}\nReply with the corrected query only."),
]


def generate_sql(question, tables):
    """Return the SQL for a question. "tables" is the list from read_schema()."""
    return ask_for_sql(QUESTION, question, tables)


def correct_sql(question, tables, failed_sql, problem):
    """Show the model its failed query and the problem, and return its new query."""
    return ask_for_sql(CORRECTION, question, tables, failed_sql=failed_sql, problem=problem[:300])


def ask_for_sql(messages, question, tables, **details):
    schema = get_schema_text(question, tables)
    if len(schema) > config.MAX_SCHEMA_LENGTH:
        raise CannotAnswerError("This database has too many tables. Please mention table names in your question.")
    # A LangChain pipeline: the output of each step goes into the next step.
    chain = ChatPromptTemplate.from_messages(messages) | RunnableLambda(ask_model) | clean_sql
    return chain.invoke({"schema": schema, "question": question, **details})


def get_schema_text(question, tables):
    return schema_to_text(choose_tables(question, tables))


def schema_to_text(tables):
    """Describe the tables to the model. Only names and types, never the user's data."""
    return "\n\n".join(table_to_text(table) for table in tables)


def table_to_text(table):
    lines = []
    for column in table.columns:
        line = f'  "{column.name}" {column.data_type}'
        if column.is_primary_key:
            line += " PRIMARY KEY"
        if column.links_to:
            line += f" -- links to {column.links_to}"
        lines.append(line)
    return f'TABLE "{table.name}"\n' + "\n".join(lines)


def choose_tables(question, tables):
    """For a big schema, keep only tables the question mentions and tables they link to."""
    if len(schema_to_text(tables)) <= config.MAX_SCHEMA_LENGTH:
        return tables

    question_words = get_words(question)
    chosen = set()
    for table in tables:
        names = [table.name] + [column.name for column in table.columns]
        if question_words & get_words(" ".join(names)):
            chosen.add(table.name)
            chosen.update(link.split(".")[0] for c in table.columns for link in c.links_to.split(", ") if link)
    return [table for table in tables if table.name in chosen] or tables


def get_words(text):
    """Split text into lowercase words without a final "s", so "Orders" matches "order_id"."""
    words = re.findall(r"[a-z0-9]+", text.lower())
    return {word.rstrip("s") for word in words if len(word) > 2}


def clean_sql(reply):
    """Keep only the SQL, because the model sometimes adds extra text around it."""
    if "CANNOT_ANSWER" in reply:
        raise CannotAnswerError("This database does not contain that information.")

    # The model often puts SQL in a Markdown block: ```sql ... ```
    block = re.search(r"```(?:sql|sqlite)?\s*(.*?)(?:```|$)", reply, re.DOTALL | re.IGNORECASE)
    text = block.group(1) if block else reply

    # Find where the SQL starts. In a sentence, only capital letters count, because
    # "with" and "select" are also English words.
    query = re.match(SQL_START, text.strip(), re.DOTALL | re.IGNORECASE) or re.search(SQL_START, text, re.DOTALL)
    if query is None:
        raise CannotAnswerError("I could not write a query for that. Please try different words.")
    return query.group(0).strip()