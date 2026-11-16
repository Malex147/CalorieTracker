import math

from calorie_tracker.domain.nutrition import Nutrition
from calorie_tracker.domain.food import Food, FoodLog


def calculate_calories(
    protein: float,
    carbohydrates: float,
    fats: float,
) -> float:
    macronutrients = [protein, carbohydrates, fats]

    if not all(
        math.isfinite(value) and value >= 0
        for value in macronutrients
    ):
        raise ValueError(
            "Macronutrient quantities must be finite and non-negative"
        )

    return protein * 4 + carbohydrates * 4 + fats * 9


def create_food_log(
    food: Food,
    quantity_g: float,
) -> FoodLog:
    if not math.isfinite(quantity_g) or quantity_g <= 0:
        raise ValueError("Food quantity must be finite and positive")

    factor = quantity_g / 100

    nutrition = Nutrition(
        calories=food.nutrition_per_100g.calories * factor,
        protein=food.nutrition_per_100g.protein * factor,
        carbohydrates=food.nutrition_per_100g.carbohydrates * factor,
        fats=food.nutrition_per_100g.fats * factor,
    )

    return FoodLog(
        id=None,
        food_id=food.id,
        quantity_g=quantity_g,
        nutrition=nutrition,
    )


def calculate_nutrition_from_food_logs(food_logs: list[FoodLog]) -> Nutrition:
    total = Nutrition(0, 0, 0, 0)
    for food in food_logs:
        total += food.nutrition

    return total
