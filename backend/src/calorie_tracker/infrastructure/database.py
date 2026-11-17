import sqlite3
from pathlib import Path
from contextlib import contextmanager
from collections.abc import Iterator

DATABASE_PATH = Path(__file__).resolve().parents[3] / "data" / "calorie_tracker.db"

def get_connection() -> sqlite3.Connection:
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


@contextmanager
def database_connection() -> Iterator[sqlite3.Connection]:
    connection = get_connection()
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()
