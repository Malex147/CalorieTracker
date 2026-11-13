import math
from datetime import datetime

from calorie_tracker.nutrition import (
    Food,
    Nutrition,
    FoodLog,
    Meal,
    MealType,
)


def main():
    nutrition = Nutrition(
        calories=195,
        protein=4.05,
        carbohydrates=42,
        fats=0.45,
    )

    print(nutrition)

    rice = Food(
        id=1,
        name="Arroz cocido",
        nutrition_per_100g=Nutrition(
            calories=130,
            protein=2.7,
            carbohydrates=28,
            fats=0.3,
        ),
    )
    print(rice.nutrition_per_100g.calories)

    meal = Meal(
        id=1,
        name="Macarrillas" ,
        meal_type=MealType.ESTIMATED,
        food_logs=[],
        nutrition=Nutrition(
            150,
            20,
            45,
            10,
        ),
        created_at=datetime(2026, 11, 10, 13, 45, 0),
    )

    print (meal.created_at)

    rice = Nutrition(200, 4, 44, 1)
    chicken = Nutrition(250, 40, 0, 5)

    total = rice + chicken

    print(total)


if __name__ == "__main__":
    main()