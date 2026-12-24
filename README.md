# SQLFusion AI

Conversational analytics for your database.

**Live app:** https://sqlfusion-ai.streamlit.app

Explore the demo database, or upload your own SQLite file, and ask a question in plain English. The app writes the SQL, checks it, runs it, and shows the result with a short explanation.

## Features

- Turns English questions into SQL with an open-source AI model that runs locally
- Checks every query before running it, and opens the database as read-only
- Shows the tables and how they connect
- A demo database is ready to use: a fictional Corporate AI Operations company with 14 tables
- A SQL editor for writing your own SELECT queries, with sample queries to start from
- Google sign-in
- Keeps each user's question history in their own browser

## Built with

Python, Streamlit, LangChain, llama.cpp, Qwen2.5-Coder-1.5B, SQLGlot, Pandas, SQLite

## How it works

1. Read the tables and columns from the uploaded file
2. Send the question and the table structure to the AI model
3. Check the SQL with SQLGlot
4. Run it. If it fails, the model gets one chance to correct it
5. Show the result, the SQL and an explanation

## Run it on your computer

```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python setup_secrets.py
streamlit run app.py
```

`setup_secrets.py` needs your own Google sign-in keys. The AI model (about 1.1 GB) downloads the first time you ask a question.

## Limits

The AI model is small, so it can make mistakes on complex questions. Check the SQL before you rely on an answer.