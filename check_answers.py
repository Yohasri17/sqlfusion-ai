"""Tests the whole app with the real AI model, without the web page.

Run it with:  python check_answers.py
"""

import time

from create_sample_db import DB_PATH, create_sample_database
from modules.assistant import answer_question
from modules.schema_reader import read_schema

# Each question with a value that must appear in the result, or in the error message.
QUESTIONS = [
    ("How many customers are there?", "4"),
    ("Which city has the most customers?", "Chennai"),
    ("What is the most expensive product?", "Backpack"),
    ("What is the total quantity sold of the product named Notebook?", "13"),
    ("Which customers have never placed an order?", "John"),
    ("What is the weather today?", "does not contain"),
]


def main():
    create_sample_database(DB_PATH)
    tables = read_schema(DB_PATH)
    correct = 0
    for question, expected in QUESTIONS:
        start = time.perf_counter()
        answer = answer_question(question, tables, DB_PATH)
        seconds = time.perf_counter() - start

        shown = answer.error if answer.result is None else answer.result.to_string(index=False)
        passed = expected in shown
        correct += passed
        print(f"\n{'OK   ' if passed else 'CHECK'} {question} ({seconds:.1f} seconds)")
        print(answer.sql)
        print(shown)
        print(answer.explanation)
    print(f"\n{correct} of {len(QUESTIONS)} as expected")


main()
