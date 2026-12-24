"""All settings in one place. Change a limit here, not inside the modules."""

from pathlib import Path

APP_TITLE = "SQLFusion AI"

ALLOWED_EXTENSIONS = ["db", "sqlite", "sqlite3"]
MIN_FILE_BYTES = 1024  # 1 KB
MAX_FILE_MB = 50  # also set in .streamlit/config.toml
MAX_FILE_BYTES = MAX_FILE_MB * 1024 * 1024

# The demo database that is ready for every visitor. The app only ever reads this file.
DEMO_DB_PATH = Path(__file__).parent / "demo_data" / "Corporate_AI_Operations_Demo.db"

# The AI model: free, open source (Apache 2.0), about 1.1 GB.
MODEL_FOLDER = Path(__file__).parent / "models"  # any .gguf file here is used first
# If the folder is empty, this file is downloaded from Hugging Face instead.
MODEL_REPO = "Qwen/Qwen2.5-Coder-1.5B-Instruct-GGUF"
MODEL_FILE = "qwen2.5-coder-1.5b-instruct-q4_k_m.gguf"
MODEL_CONTEXT = 4096  # how many tokens (word pieces) the model can handle at once
MAX_ANSWER_TOKENS = 400
MODEL_THREADS = 2  # the free host gives at most 2 processor cores
ANSWER_TIMEOUT_SECONDS = 300  # after this, the page stops waiting and shows a message

MAX_QUESTION_LENGTH = 500
MAX_SQL_LENGTH = 5000  # for SQL typed in the editor
MAX_SCHEMA_LENGTH = 6000  # in characters, about 3,000 tokens; bigger schemas are shortened
HISTORY_LIMIT = 10  # how many questions the sidebar remembers

TIMEZONE = "Asia/Kolkata"  # used for the sign-in times in your Google Sheet
QUERY_TIMEOUT_SECONDS = 10
MAX_RESULT_ROWS = 1000
MAX_VALUE_BYTES = 1024 * 1024  # 1 MB for one value, so that a query cannot fill the memory