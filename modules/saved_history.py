"""Keeps each user's history in their own browser, so it is still there after a refresh.

Python runs on the server and cannot reach the browser's storage, so a few lines of
JavaScript do that part. The server and the Google Sheet never store the history.
"""

import hashlib
import json
import logging

import pandas as pd
import streamlit as st

import config
from modules import auth, session
from modules.assistant import Answer

logger = logging.getLogger(__name__)

SAVED_ROWS = 50  # rows kept for each answer
MAX_SAVED_CHARACTERS = 50_000  # a bigger answer is kept without its rows

# Joins the answers already in this browser with the ones from Python, drops the cleared
# ones, and saves the rest. The first time, it also sends them back to Python.
JAVASCRIPT = """
export default function ({ data, setStateValue }) {
  let answers = [];
  try {
    const old = JSON.parse(localStorage.getItem(data.key)) || { cleared: 0, answers: [] };
    const cleared = Math.max(old.cleared, data.cleared);
    const byTime = new Map([...old.answers, ...data.answers].map((answer) => [answer.time, answer]));
    answers = [...byTime.values()]
      .filter((answer) => answer.time > cleared)
      .sort((a, b) => b.time - a.time)
      .slice(0, data.limit);
    localStorage.setItem(data.key, JSON.stringify({ cleared, answers }));
  } catch (error) {
    console.warn("The history could not be saved in this browser", error);
  }
  if (!data.loaded) setStateValue("saved", answers);
}
"""

browser_storage = st.components.v2.component("saved_history", js=JAVASCRIPT)


def is_loaded():
    """False for a moment after a refresh, until the browser has sent the history."""
    return st.session_state.get("history_loaded", False)


def sync_history():
    """Call this at the end of every page. It loads the history once, then saves each change."""
    from_browser = browser_storage(
        key="saved_history",
        data={
            "key": get_storage_key(auth.get_user()["email"]),
            "answers": [{"time": answer.asked_at, "text": to_text(answer)} for answer in session.get_history()],
            "cleared": session.get_cleared_at(),
            "limit": config.HISTORY_LIMIT,
            "loaded": is_loaded(),
        },
        on_saved_change=lambda: None,
    ).saved

    if from_browser is not None and not is_loaded():
        st.session_state.history_loaded = True
        session.add_saved_answers(read_answers(from_browser))
        st.rerun()  # draws the page again, now with the history


def get_storage_key(email):
    """A different key for each account, so two people who share a browser have separate lists."""
    return "sqlfusion-history-" + hashlib.sha256(email.lower().encode()).hexdigest()


def to_text(answer):
    """Turn an answer into text, because browser storage can only hold text."""
    saved = {
        "question": answer.question,
        "sql": answer.sql,
        "explanation": answer.explanation,
        "error": answer.error,
        "database": answer.database,
        "asked_at": answer.asked_at,
    }
    if answer.result is None:
        return json.dumps(saved)

    rows = answer.result.head(SAVED_ROWS)
    table = {"columns": list(rows.columns), "rows": rows.values.tolist()}
    note = f"\n\nThe history keeps only the first {SAVED_ROWS} rows." if len(answer.result) > SAVED_ROWS else ""
    text = json.dumps({**saved, "explanation": answer.explanation + note, "table": table}, default=str)
    if len(text) <= MAX_SAVED_CHARACTERS:
        return text

    note = "\n\nThis result was too large to keep in the history. Ask again to see it."
    return json.dumps({**saved, "explanation": answer.explanation + note})


def read_answers(from_browser):
    """Turn the saved text back into answers. Skip anything that is damaged."""
    answers = []
    for item in from_browser:
        try:
            saved = json.loads(item["text"])
            table = saved.pop("table", None)
            result = pd.DataFrame(table["rows"], columns=table["columns"], dtype=object) if table else None
            answers.append(Answer(**saved, result=result))
        except Exception:
            logger.warning("Skipped a saved answer that could not be read")
    return answers