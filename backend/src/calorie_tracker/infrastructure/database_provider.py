from pathlib import Path

from calorie_tracker.infrastructure.database import database_connection

class DatabaseProvider:
    def __init__(self, database_path: Path | None = None):
        self.database_path = database_path

    def connection(self):
        return database_connection(self.database_path)
