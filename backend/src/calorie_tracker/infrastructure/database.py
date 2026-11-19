import sqlite3
from pathlib import Path
from contextlib import contextmanager
from collections.abc import Iterator

DATABASE_PATH = Path(__file__).resolve().parents[3] / "data" / "calorie_tracker.db"

def get_connection(
    database_path: Path | None = None
) -> sqlite3.Connection:
    if database_path is None:
        database_path = DATABASE_PATH

    connection = sqlite3.connect(database_path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


@contextmanager
def database_connection(
    database_path: Path = DATABASE_PATH
) -> Iterator[sqlite3.Connection]:
    connection = get_connection(database_path)

    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()
