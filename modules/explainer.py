"""Explains a SQL query in simple English, using the AI model."""

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda

from modules.ai_model import ask_model

RULES = """Explain what this SQL query finds, for a reader who does not know SQL.
Use one or two short sentences. Do not write SQL. Do not guess the results."""

PROMPT = ChatPromptTemplate.from_messages([
    ("system", RULES),
    ("human", "Question: {question}\n\nSQL:\n{sql}"),
])


def explain_sql(question, sql):
    """The model sees only the question and the SQL, never the result rows."""
    chain = PROMPT | RunnableLambda(ask_model) | clean_explanation
    return chain.invoke({"question": question, "sql": sql})


def clean_explanation(reply):
    # The page reads text as Markdown, where $ starts a formula and [ starts a link.
    return reply.strip().replace("$", "\\$").replace("[", "\\[")
