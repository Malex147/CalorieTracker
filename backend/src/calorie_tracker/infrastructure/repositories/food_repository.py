import sqlite3

from calorie_tracker.domain.exceptions import FoodInUseError
from calorie_tracker.domain.food import Food
from calorie_tracker.infrastructure.database_provider import DatabaseProvider
from calorie_tracker.domain.nutrition import Nutrition


class FoodRepository:
    def __init__(self, database_provider: DatabaseProvider) -> None:
        self._database_provider = database_provider

    def save(self, food: Food) -> Food:
        if food.id is not None:
            raise ValueError("Cannot save a food that already has an ID")

        with self._database_provider.connection() as connection:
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

    def get_by_id(self, food_id: int) -> Food | None:
        with self._database_provider.connection() as connection:
            row = connection.execute(
                """
                SELECT id, name, calories, protein, carbohydrates, fats
                FROM foods
                WHERE id = ?
                """,
                (food_id,),
            ).fetchone()

        if row is None:
            return None

        return Food(
            id=row["id"],
            name=row["name"],
            nutrition_per_100g=Nutrition(
                calories=row["calories"],
                protein=row["protein"],
                carbohydrates=row["carbohydrates"],
                fats=row["fats"],
            ),
        )
    
    def get_all(self) -> list[Food]:
        with self._database_provider.connection() as connection:
            rows = connection.execute(
                """
                SELECT id, name, calories, protein, carbohydrates, fats
                FROM foods
                ORDER BY name
                """
            ).fetchall()

        return [
            Food(
                id=row["id"],
                name=row["name"],
                nutrition_per_100g=Nutrition(
                    calories=row["calories"],
                    protein=row["protein"],
                    carbohydrates=row["carbohydrates"],
                    fats=row["fats"],
                ),
            )
            for row in rows
        ]


    def update(self, food: Food) -> Food | None:
        if food.id is None:
            return None

        with self._database_provider.connection() as connection:
            cursor = connection.execute(
                """
                UPDATE foods
                SET
                    name = ?,
                    calories = ?,
                    protein = ?,
                    carbohydrates = ?,
                    fats = ?
                WHERE id = ?
                """,
                (
                    food.name,
                    food.nutrition_per_100g.calories,
                    food.nutrition_per_100g.protein,
                    food.nutrition_per_100g.carbohydrates,
                    food.nutrition_per_100g.fats,
                    food.id,
                ),
            )

            if cursor.rowcount == 0:
                return None

        return food


    def delete(self, food_id: int) -> bool:
        try:
            with self._database_provider.connection() as connection:
                cursor = connection.execute(
                    """
                    DELETE FROM foods
                    WHERE id = ?
                    """,
                    (food_id,),
                )

                return cursor.rowcount > 0

        except sqlite3.IntegrityError as error:
            raise FoodInUseError(
                f"Cannot delete food with ID {food_id}: it is being used in meal records"
            ) from error