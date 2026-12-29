import sqlite3
from pathlib import Path

from app.db.connection import enable_foreign_keys

PROJECT_DIR = Path(__file__).resolve().parents[2]
DB_PATH = PROJECT_DIR / "idol.db"
DATA_DIR = PROJECT_DIR / "data"


def connect_db():
    connection = sqlite3.connect(DB_PATH, check_same_thread=False)
    connection.row_factory = sqlite3.Row
    enable_foreign_keys(connection)
    return connection


def get_db():
    connection = connect_db()
    try:
        yield connection
    finally:
        connection.close()
