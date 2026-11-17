from calorie_tracker.domain.food import Food
from calorie_tracker.domain.nutrition import Nutrition
from calorie_tracker.infrastructure.database import database_connection

def save(food: Food) -> Food:
    with database_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO foods (
                name, calories, protein, carbohydrates, fats
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                food.name,
                food.nutrition_per_100g.calories,
                food.nutrition_per_100g.protein,
                food.nutrition_per_100g.carbohydrates,
                food.nutrition_per_100g.fats,
            ),
        )

        return Food(
            id=cursor.lastrowid,
            name=food.name,
            nutrition_per_100g=food.nutrition_per_100g,
        )