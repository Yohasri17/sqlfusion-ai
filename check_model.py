"""Tests the AI model without the web page. Shows SQL, answer time and memory.

Run it with:  python check_model.py
Or with your own database and question:
    python check_model.py my.db "How many customers are there?"
"""

import resource
import sys
import time
from pathlib import Path

from create_sample_db import DB_PATH, create_sample_database
from modules.ai_model import load_model
from modules.schema_reader import read_schema
from modules.sql_generator import CannotAnswerError, generate_sql

SAMPLE_QUESTIONS = [
    "How many customers are in each city?",
    "Which products cost more than 100?",
    "What is the total quantity sold for each product name?",
    "What is the weather today?",  # the model should say it cannot answer
]


def show_memory(label):
    # Linux reports the highest memory use so far, in KB.
    peak_gb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024 / 1024
    print(f"{label}: highest memory use so far {peak_gb:.2f} GB")


def main():
    if len(sys.argv) == 3:
        db_path, questions = Path(sys.argv[1]), [sys.argv[2]]
    else:
        create_sample_database(DB_PATH)
        db_path, questions = DB_PATH, SAMPLE_QUESTIONS
    tables = read_schema(db_path)

    start = time.perf_counter()
    load_model()
    print(f"Model loaded in {time.perf_counter() - start:.1f} seconds")
    show_memory("After loading")

    for question in questions:
        start = time.perf_counter()
        try:
            answer = generate_sql(question, tables)
        except CannotAnswerError as error:
            answer = f"No SQL: {error}"
        print(f"\nQuestion: {question}\n{answer}\nTime: {time.perf_counter() - start:.1f} seconds")

    print()
    show_memory("After all questions")


main()
