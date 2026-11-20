
from datetime import datetime

from calorie_tracker.domain.food import FoodLog
from calorie_tracker.domain.meal import Meal, MealType
from calorie_tracker.domain.nutrition import Nutrition
from calorie_tracker.infrastructure.database_provider import DatabaseProvider


class MealRepository:
    def __init__(self, database_provider: DatabaseProvider) -> None:
        self._database_provider = database_provider

    def save(self, meal: Meal) -> Meal:
        if meal.id is not None:
            raise ValueError("Cannot save a meal that already has an ID")

        with self._database_provider.connection() as connection:
            cursor = connection.execute(
                """
                INSERT INTO meals (
                    name, meal_type, created_at,
                    calories, protein, carbohydrates, fats
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    meal.name,
                    meal.meal_type.value,
                    meal.created_at.isoformat(),
                    meal.nutrition.calories,
                    meal.nutrition.protein,
                    meal.nutrition.carbohydrates,
                    meal.nutrition.fats,
                ),
            )

            meal_id = cursor.lastrowid
            saved_food_logs = []

            for food_log in meal.food_logs:
                cursor = connection.execute(
                    """
                    INSERT INTO food_logs (
                        meal_id, food_id, quantity_g,
                        calories, protein, carbohydrates, fats
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        meal_id,
                        food_log.food_id,
                        food_log.quantity_g,
                        food_log.nutrition.calories,
                        food_log.nutrition.protein,
                        food_log.nutrition.carbohydrates,
                        food_log.nutrition.fats,
                    ),
                )

                saved_food_logs.append(
                    FoodLog(
                        id=cursor.lastrowid,
                        food_id=food_log.food_id,
                        quantity_g=food_log.quantity_g,
                        nutrition=food_log.nutrition,
                    )
                )

        if meal.meal_type == MealType.DETAILED:
            return Meal(
                id=meal_id,
                name=meal.name,
                meal_type=meal.meal_type,
                created_at=meal.created_at,
                _food_logs=saved_food_logs,
            )

        return Meal(
            id=meal_id,
            name=meal.name,
            meal_type=meal.meal_type,
            created_at=meal.created_at,
            initial_nutrition=meal.nutrition,
        )

    @staticmethod
    def _build_meal(meal_row, food_log_rows) -> Meal:
        meal_type = MealType(meal_row["meal_type"])
        created_at = datetime.fromisoformat(meal_row["created_at"])

        if meal_type == MealType.DETAILED:
            food_logs = [
                FoodLog(
                    id=row["id"],
                    food_id=row["food_id"],
                    quantity_g=row["quantity_g"],
                    nutrition=Nutrition(
                        calories=row["calories"],
                        protein=row["protein"],
                        carbohydrates=row["carbohydrates"],
                        fats=row["fats"],
                    ),
                )
                for row in food_log_rows
            ]

            return Meal(
                id=meal_row["id"],
                name=meal_row["name"],
                meal_type=meal_type,
                created_at=created_at,
                _food_logs=food_logs,
            )

        return Meal(
            id=meal_row["id"],
            name=meal_row["name"],
            meal_type=meal_type,
            created_at=created_at,
            initial_nutrition=Nutrition(
                calories=meal_row["calories"],
                protein=meal_row["protein"],
                carbohydrates=meal_row["carbohydrates"],
                fats=meal_row["fats"],
            ),
        )

    def get_by_id(self, meal_id: int) -> Meal | None:
        with self._database_provider.connection() as connection:
            meal_row = connection.execute(
                """
                SELECT id, name, meal_type, created_at,
                       calories, protein, carbohydrates, fats
                FROM meals
                WHERE id = ?
                """,
                (meal_id,),
            ).fetchone()

            if meal_row is None:
                return None

            food_log_rows = connection.execute(
                """
                SELECT id, food_id, quantity_g,
                       calories, protein, carbohydrates, fats
                FROM food_logs
                WHERE meal_id = ?
                ORDER BY id
                """,
                (meal_id,),
            ).fetchall()

            return self._build_meal(meal_row, food_log_rows)

    def get_all(self) -> list[Meal]:
        with self._database_provider.connection() as connection:
            meal_rows = connection.execute(
                """
                SELECT id, name, meal_type, created_at,
                       calories, protein, carbohydrates, fats
                FROM meals
                ORDER BY created_at
                """
            ).fetchall()

            meals = []

            for meal_row in meal_rows:
                food_log_rows = connection.execute(
                    """
                    SELECT id, food_id, quantity_g,
                           calories, protein, carbohydrates, fats
                    FROM food_logs
                    WHERE meal_id = ?
                    ORDER BY id
                    """,
                    (meal_row["id"],),
                ).fetchall()

                meals.append(
                    self._build_meal(meal_row, food_log_rows)
                )

            return meals

    def update(self, meal: Meal) -> Meal | None:
        if meal.id is None:
            return None

        with self._database_provider.connection() as connection:
            cursor = connection.execute(
                """
                UPDATE meals
                SET
                    name = ?,
                    meal_type = ?,
                    created_at = ?,
                    calories = ?,
                    protein = ?,
                    carbohydrates = ?,
                    fats = ?
                WHERE id = ?
                """,
                (
                    meal.name,
                    meal.meal_type.value,
                    meal.created_at.isoformat(),
                    meal.nutrition.calories,
                    meal.nutrition.protein,
                    meal.nutrition.carbohydrates,
                    meal.nutrition.fats,
                    meal.id,
                ),
            )

            if cursor.rowcount == 0:
                return None

            connection.execute(
                "DELETE FROM food_logs WHERE meal_id = ?",
                (meal.id,),
            )

            saved_food_logs = []

            for food_log in meal.food_logs:
                cursor = connection.execute(
                    """
                    INSERT INTO food_logs (
                        meal_id, food_id, quantity_g,
                        calories, protein, carbohydrates, fats
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        meal.id,
                        food_log.food_id,
                        food_log.quantity_g,
                        food_log.nutrition.calories,
                        food_log.nutrition.protein,
                        food_log.nutrition.carbohydrates,
                        food_log.nutrition.fats,
                    ),
                )

                saved_food_logs.append(
                    FoodLog(
                        id=cursor.lastrowid,
                        food_id=food_log.food_id,
                        quantity_g=food_log.quantity_g,
                        nutrition=food_log.nutrition,
                    )
                )

        if meal.meal_type == MealType.DETAILED:
            return Meal(
                id=meal.id,
                name=meal.name,
                meal_type=meal.meal_type,
                created_at=meal.created_at,
                _food_logs=saved_food_logs,
            )

        return Meal(
            id=meal.id,
            name=meal.name,
            meal_type=meal.meal_type,
            created_at=meal.created_at,
            initial_nutrition=meal.nutrition,
        )

    def delete(self, meal_id: int) -> bool:
        with self._database_provider.connection() as connection:
            meal_row = connection.execute(
                "SELECT id FROM meals WHERE id = ?",
                (meal_id,),
            ).fetchone()

            if meal_row is None:
                return False

            connection.execute(
                "DELETE FROM food_logs WHERE meal_id = ?",
                (meal_id,),
            )

            connection.execute(
                "DELETE FROM meals WHERE id = ?",
                (meal_id,),
            )

            return True
