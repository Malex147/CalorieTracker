from calorie_tracker.infrastructure.database import database_connection

with database_connection() as connection:
    tables = connection.execute(
        "SELECT name FROM sqlite_master WHERE type = 'table'"
    ).fetchall()

    for table in tables:
        print(table["name"])