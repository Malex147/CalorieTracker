from calorie_tracker.infrastructure.database import database_connection
from calorie_tracker.infrastructure.schema import create_tables


def initialize_database() -> None:
    with database_connection() as connection:
        create_tables(connection)
