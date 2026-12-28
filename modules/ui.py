"""The pieces of HTML that Streamlit does not have. The styles are in assets/style.css."""

import re
from html import escape
from pathlib import Path

import streamlit as st

import config

ASSETS = Path(__file__).parent.parent / "assets"
LOGO_PATH = ASSETS / "logo.svg"


def icon(name):
    """One icon from Google's Material Symbols, which Streamlit already loads."""
    return f'<span class="icon" aria-hidden="true">{name}</span>'


LOGO = '<span class="mark"><i></i><i></i></span>'  # two circles, drawn by style.css

# A small copy of the Ask page for the sign-in page. The numbers are an illustration.
EXAMPLE = f"""
<div class="window">
  <div class="window-menu"><b>SQLFusion AI</b>
    <span>Database</span>
    <span>Schema</span>
    <span class="now">Ask</span>
    <span>History</span>
  </div>
  <div class="window-page">
    <p class="window-question">{icon("forum")}Which languages do we use most?<b>Get the answer</b></p>
    <p>Python is used in the most projects, followed by TypeScript.</p>
    <table>
      <tr><th>language</th><th></th><th>projects</th></tr>
      <tr><td>Python</td><td><span class="bar" style="width: 100%"></span></td><td>48</td></tr>
      <tr><td>TypeScript</td><td><span class="bar" style="width: 65%"></span></td><td>31</td></tr>
      <tr><td>Java</td><td><span class="bar" style="width: 40%"></span></td><td>19</td></tr>
      <tr><td>Go</td><td><span class="bar" style="width: 25%"></span></td><td>12</td></tr>
    </table>
    <pre><b>SELECT</b> language, <b>COUNT</b>(*) <b>AS</b> projects
<b>FROM</b> projects
<b>GROUP BY</b> language
<b>ORDER BY</b> projects <b>DESC</b></pre>
  </div>
</div>
"""

LABEL_ICONS = {"Answer": "table_chart", "SQL": "code"}

# escape() below stops names and values from being read as HTML.


def escape_markdown(text):
    """Show a file name exactly as it is, where Streamlit would read * or _ or : as formatting."""
    return re.sub(r"([^\w\s]|_)", r"\\\1", text)


def load_style():
    st.html(ASSETS / "style.css")


def show_brand():
    st.html(f'<div class="brand">{LOGO}{config.APP_TITLE}</div>')


def show_example():
    st.html(EXAMPLE)


def show_page_title(title, text):
    st.html(f'<h1 class="page-title">{escape(title)}</h1><p class="page-text">{escape(text)}</p>')


def show_hero(title, text, figures=None):
    """The large glass panel. figures is a dictionary such as {"tables": 4}."""
    numbers = "".join(f"<div><b>{value:,}</b>{escape(name)}</div>" for name, value in (figures or {}).items())
    st.html(
        f'<div class="hero"><h1 class="hero-title">{escape(title)}</h1><p class="hero-text">{escape(text)}</p>'
        f'{f"<div class=figures>{numbers}</div>" if numbers else ""}</div>'
    )


def show_database_label(text):
    """A small label above the database, so the demo and the user's own file look different."""
    st.html(f'<p class="database-label">{icon("database")}{escape(text)}</p>')


def show_disclaimer(text):
    """The highlighted box under the demo database."""
    st.html(f'<div class="disclaimer">{icon("info")}<p>{escape(text)}</p></div>')


def show_workspace_note(text):
    st.html(f'<p class="workspace-note">{icon("info")}<span>{escape(text)}</span></p>')


def show_side_note(label, value):
    st.html(f'<div class="side-note"><span>{escape(label)}</span><b>{escape(value)}</b></div>')


def show_empty(title, text):
    st.html(f'<div class="empty">{LOGO}<h2>{escape(title)}</h2><p>{escape(text)}</p></div>')


def show_question(question):
    st.html(f'<p class="answer-question">{icon("forum")}{escape(question)}</p>')


def show_label(text):
    st.html(f'<p class="label">{icon(LABEL_ICONS[text])}{escape(text)}</p>')


def show_big_value(value, name):
    st.html(f'<p class="big-value"><b>{escape(value)}</b><span>{escape(name)}</span></p>')


def show_row(title, text):
    """One item in a list."""
    st.html(f'<p class="row-title">{escape(title)}</p><p class="row-text">{escape(text)}</p>')


def show_details(details):
    rows = "".join(f"<dt>{escape(name)}</dt><dd>{escape(value)}</dd>" for name, value in details.items())
    st.html(f'<dl class="details">{rows}</dl>')