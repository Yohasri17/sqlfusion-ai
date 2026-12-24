"""The demo database that every visitor can use without uploading anything.

Visitors can only read it (see modules/database.py and modules/query_runner.py).
To replace it, the owner puts a new file in demo_data and pushes it to GitHub.
"""

import streamlit as st

import config
from modules.schema_reader import read_schema

NAME = "Corporate AI Operations"

DISCLAIMER = (
    "Note: This is a sample Corporate AI Operations database preloaded for SQLFusion demonstration purposes. "
    "It contains fictional business data covering AI projects, employees, clients, models, deployments and "
    "performance metrics. You can explore the database and execute SQL queries to practise and evaluate "
    "SQLFusion's capabilities. Your own database can also be uploaded for independent SQL analysis."
)

WORKSPACE_NOTE = (
    "Exploring SQLFusion? This demo includes a preloaded Corporate AI sample database. "
    "Run SQL queries to explore the data and test the application's capabilities."
)
# Shown on the Ask page. Each one needs only one table, which suits the small AI model.
SAMPLE_QUESTIONS = [
    "How many projects are there?",
    "Which 5 projects have the highest budget?",
    "What is the monthly cost per environment?",
    "How many support tickets per priority?",
    "What is the average salary per job title?",
]
# Button text -> the SQL it puts in the editor. Each one shows a different SQL skill.
SAMPLE_QUERIES = {
    "Projects and their clients (JOIN)": """SELECT p.project_name, c.company_name, p.project_status, p.budget
FROM ai_projects AS p
JOIN clients AS c ON c.client_id = p.client_id
ORDER BY p.budget DESC""",
    "Monthly cost by environment (GROUP BY)": """SELECT environment, COUNT(*) AS deployments, ROUND(SUM(monthly_cost), 2) AS total_monthly_cost
FROM deployments
GROUP BY environment
ORDER BY total_monthly_cost DESC""",
    "Most accurate projects (HAVING)": """SELECT p.project_name, COUNT(*) AS evaluations, ROUND(AVG(e.accuracy_score), 1) AS avg_accuracy
FROM evaluations AS e
JOIN ai_projects AS p ON p.project_id = e.project_id
GROUP BY p.project_id
HAVING AVG(e.accuracy_score) > 80
ORDER BY avg_accuracy DESC""",
    "Above-average budgets (subquery)": """SELECT project_name, project_type, budget
FROM ai_projects
WHERE budget > (SELECT AVG(budget) FROM ai_projects)
ORDER BY budget DESC""",
    "Paid and overdue by client (CTE)": """WITH totals AS (
    SELECT client_id,
           SUM(CASE WHEN payment_status = 'Paid' THEN amount ELSE 0 END) AS paid,
           SUM(CASE WHEN payment_status = 'Overdue' THEN amount ELSE 0 END) AS overdue
    FROM invoices
    GROUP BY client_id
)
SELECT c.company_name, ROUND(t.paid, 2) AS paid, ROUND(t.overdue, 2) AS overdue
FROM totals AS t
JOIN clients AS c ON c.client_id = t.client_id
ORDER BY t.overdue DESC
LIMIT 10""",
    "Salary rank by department (window)": """SELECT d.department_name, e.first_name, e.last_name, e.annual_salary,
       RANK() OVER (PARTITION BY d.department_id ORDER BY e.annual_salary DESC) AS salary_rank
FROM employees AS e
JOIN departments AS d ON d.department_id = e.department_id
ORDER BY d.department_name, salary_rank""",
}


# The structure is read once, then shared by every visitor. The file itself is never copied.
@st.cache_resource(show_spinner=False)
def load_demo():
    return {"name": NAME, "path": config.DEMO_DB_PATH, "schema": read_schema(config.DEMO_DB_PATH), "is_demo": True}