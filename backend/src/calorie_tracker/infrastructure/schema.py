
def create_tables(connection):
    connection.execute("""
        CREATE TABLE IF NOT EXISTS foods (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            calories REAL NOT NULL,
            protein REAL NOT NULL,
            carbohydrates REAL NOT NULL,
            fats REAL NOT NULL
        )
    """)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS meals (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            meal_type TEXT NOT NULL,
            created_at TEXT NOT NULL,
            calories REAL NOT NULL CHECK (calories >= 0),
            protein REAL NOT NULL CHECK (protein >= 0),
            carbohydrates REAL NOT NULL CHECK (carbohydrates >= 0),
            fats REAL NOT NULL CHECK (fats >= 0)
        )
    """)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS food_logs (
            id INTEGER PRIMARY KEY,
            meal_id INTEGER NOT NULL,
            food_id INTEGER NOT NULL,
            quantity_g REAL NOT NULL CHECK (quantity_g > 0),
            calories REAL NOT NULL CHECK (calories >= 0),
            protein REAL NOT NULL CHECK (protein >= 0),
            carbohydrates REAL NOT NULL CHECK (carbohydrates >= 0),
            fats REAL NOT NULL CHECK (fats >= 0),

            FOREIGN KEY (meal_id) REFERENCES meals(id),
            FOREIGN KEY (food_id) REFERENCES foods(id)
        )
    """)

