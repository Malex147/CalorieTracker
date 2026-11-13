import pytest
import math
from datetime import datetime

from calorie_tracker.nutrition import (
    Meal,
    MealType,
    Nutrition,
    Food,
    FoodLog,
    calculate_calories,
    create_food_log,
    calculate_nutrition_from_food_logs,
)

@pytest.mark.parametrize(
    "protein, carbohydrates, fats, expected",
    [
        (10, 10, 10, 170),
        (20, 0, 0, 80),
        (0, 30, 0, 120),
        (0, 0, 10, 90),
        (0, 0, 0, 0),
    ],
)
def test_calculate_calories(protein, carbohydrates, fats, expected):
    result = calculate_calories(protein, carbohydrates, fats)

    assert result == expected

@pytest.mark.parametrize(
    "protein, carbohydrates, fats",
    [
        (-10, 20, 10),
        (10, -20, 10),
        (10, 20, -10),
    ],
)
def test_calculate_calories_rejects_negative_values(
    protein,
    carbohydrates,
    fats
):
    with pytest.raises(ValueError):
        calculate_calories(protein, carbohydrates, fats)

@pytest.mark.parametrize(
    "invalid_value",
    [
        float("nan"),
        float("inf"),
        float("-inf"),
    ],
)
def test_nutrition_rejects_non_finite_values(invalid_value):
    with pytest.raises(ValueError):
        Nutrition(
            calories=invalid_value,
            protein=2.7,
            carbohydrates=28,
            fats=0.3,
        )

@pytest.mark.parametrize(
    "invalid_value",
    [-1, -10, -0.5],
)
def test_nutrition_rejects_negative_values(invalid_value):
    with pytest.raises(ValueError):
        Nutrition(
            calories=invalid_value,
            protein=2,
            carbohydrates=3,
            fats=1,
        )

@pytest.mark.parametrize(
    "quantity_g, expected_calories",
    [
        (180, 234),
        (100, 130),
        (50, 65),
    ],
)
def test_create_food_log(quantity_g, expected_calories):
    food = Food(
        1,
        "Arroz",
        Nutrition(130, 3, 28, 0.5),
    )

    result = create_food_log(food, quantity_g)

    assert result.food_id == 1
    assert result.quantity_g == quantity_g
    assert result.nutrition.calories == expected_calories

@pytest.mark.parametrize(
    "quantity_g",
    [
        -20,
        0,
        float("nan"),
        float("inf"),
        float("-inf"),
    ],
)
def test_create_food_log_rejects_invalid_quantity(quantity_g):
    food = Food(
        1,
        "Arroz",
        Nutrition(130, 3, 28, 0.5),
    )

    with pytest.raises(ValueError):
        create_food_log(food, quantity_g)

food = Food(
    id=1,
    name="Arroz",
    nutrition_per_100g=Nutrition(130, 3, 28, 0.5),
)

food_log = create_food_log(food, 150)

def test_estimated_meal_accepts_nutrition():
    meal = Meal(
        id=None,
        name="Macarrones",
        meal_type=MealType.ESTIMATED,
        food_logs=[],
        nutrition=Nutrition(500, 20, 60, 15),
        created_at=datetime.now(),
    )

    assert meal.nutrition == Nutrition(500, 20, 60, 15)


def test_estimated_meal_rejects_food_logs():
    food = Food(
        id=1,
        name="Arroz",
        nutrition_per_100g=Nutrition(130, 3, 28, 0.5),
    )
    food_log = create_food_log(food, 150)

    with pytest.raises(ValueError):
        Meal(
            id=None,
            name="Macarrones",
            meal_type=MealType.ESTIMATED,
            food_logs=[food_log],
            nutrition=Nutrition(500, 20, 60, 15),
            created_at=datetime.now(),
        )


def test_estimated_meal_requires_nutrition():
    with pytest.raises(ValueError):
        Meal(
            id=None,
            name="Macarrones",
            meal_type=MealType.ESTIMATED,
            food_logs=[],
            created_at=datetime.now(),
        )


def test_detailed_meal_calculates_nutrition():
    food = Food(
        id=1,
        name="Arroz",
        nutrition_per_100g=Nutrition(130, 3, 28, 0.5),
    )
    food_log = create_food_log(food, 150)

    meal = Meal(
        id=None,
        name="Arroz cocido",
        meal_type=MealType.DETAILED,
        food_logs=[food_log],
        created_at=datetime.now(),
    )

    assert meal.nutrition == food_log.nutrition


def test_detailed_meal_rejects_empty_food_logs():
    with pytest.raises(ValueError):
        Meal(
            id=None,
            name="Arroz cocido",
            meal_type=MealType.DETAILED,
            food_logs=[],
            created_at=datetime.now(),
        )


def test_detailed_meal_rejects_manual_nutrition():
    food = Food(
        id=1,
        name="Arroz",
        nutrition_per_100g=Nutrition(130, 3, 28, 0.5),
    )
    food_log = create_food_log(food, 150)

    with pytest.raises(ValueError):
        Meal(
            id=None,
            name="Arroz cocido",
            meal_type=MealType.DETAILED,
            food_logs=[food_log],
            nutrition=Nutrition(500, 20, 60, 15),
            created_at=datetime.now(),
        )

def test_estimated_meal_rejects_food_logs():
    with pytest.raises(ValueError):
        Meal(
            id=None,
            name="Macarrones",
            meal_type=MealType.ESTIMATED,
            food_logs=[food_log],
            nutrition=Nutrition(500, 20, 60, 15),
            created_at=datetime.now(),
        )

def test_calculate_nutrition_from_empty_food_logs():
    result = calculate_nutrition_from_food_logs([])

    assert result == Nutrition(0, 0, 0, 0)


def test_calculate_nutrition_from_one_food_log():
    food = Food(
        id=1,
        name="Arroz",
        nutrition_per_100g=Nutrition(130, 3, 28, 0.5),
    )
    food_log = create_food_log(food, 150)

    result = calculate_nutrition_from_food_logs([food_log])

    assert result.calories == pytest.approx(195)
    assert result.protein == pytest.approx(4.5)
    assert result.carbohydrates == pytest.approx(42)
    assert result.fats == pytest.approx(0.75)


def test_calculate_nutrition_from_multiple_food_logs():
    rice = Food(
        id=1,
        name="Arroz",
        nutrition_per_100g=Nutrition(130, 3, 28, 0.5),
    )
    chicken = Food(
        id=2,
        name="Pollo",
        nutrition_per_100g=Nutrition(165, 31, 0, 3.6),
    )

    rice_log = create_food_log(rice, 150)
    chicken_log = create_food_log(chicken, 200)

    result = calculate_nutrition_from_food_logs([rice_log, chicken_log])

    assert result.calories == pytest.approx(525)
    assert result.protein == pytest.approx(66.5)
    assert result.carbohydrates == pytest.approx(42)
    assert result.fats == pytest.approx(7.95)