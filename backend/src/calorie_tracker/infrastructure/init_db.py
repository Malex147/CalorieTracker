from calorie_tracker.infrastructure.database_provider import DatabaseProvider
from calorie_tracker.infrastructure.schema import create_tables


def initialize_database(database_provider: DatabaseProvider) -> None:
    with database_provider.connection() as connection:
        create_tables(connection)