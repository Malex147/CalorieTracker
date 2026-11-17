from calorie_tracker.infrastructure.database import database_connection

def test_database_connection():
    with database_connection() as connection:
        result = connection.execute("SELECT 1").fetchone()

        assert result["1"] == 1

    assert connection is not None