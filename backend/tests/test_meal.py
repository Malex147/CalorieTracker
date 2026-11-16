from datetime import datetime
import pytest

from calorie_tracker.domain.nutrition import Nutrition
from calorie_tracker.domain.food import Food
from calorie_tracker.domain.meal import Meal, MealType
from calorie_tracker.domain.nutrition_calculations import create_food_log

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
        _food_logs=[],
        initial_nutrition=Nutrition(500, 20, 60, 15),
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
            _food_logs=[food_log],
            initial_nutrition=Nutrition(500, 20, 60, 15),
            created_at=datetime.now(),
        )


def test_estimated_meal_requires_nutrition():
    with pytest.raises(ValueError):
        Meal(
            id=None,
            name="Macarrones",
            meal_type=MealType.ESTIMATED,
            _food_logs=[],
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
        _food_logs=[food_log],
        created_at=datetime.now(),
    )

    assert meal.nutrition == food_log.nutrition


def test_detailed_meal_rejects_empty_food_logs():
    with pytest.raises(ValueError):
        Meal(
            id=None,
            name="Arroz cocido",
            meal_type=MealType.DETAILED,
            _food_logs=[],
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
            _food_logs=[food_log],
            initial_nutrition=Nutrition(500, 20, 60, 15),
            created_at=datetime.now(),
        )


def test_add_food_log_updates_meal_nutrition():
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

    meal = Meal(
        id=None,
        name="Arroz con pollo",
        meal_type=MealType.DETAILED,
        _food_logs=[rice_log],
        created_at=datetime.now(),
    )

    meal.add_food_log(chicken_log)

    assert len(meal.food_logs) == 2
    assert meal.nutrition == Nutrition(525, 66.5, 42, 7.95)


def test_add_food_log_rejects_estimated_meals():
    meal = Meal(
        id=None,
        name="Comida estimada",
        meal_type=MealType.ESTIMATED,
        initial_nutrition=Nutrition(500, 30, 50, 15),
        created_at=datetime.now(),
    )

    food = Food(
        id=1,
        name="Arroz",
        nutrition_per_100g=Nutrition(130, 3, 28, 0.5),
    )

    with pytest.raises(ValueError):
        meal.add_food_log(create_food_log(food, 100))


def test_add_food_log_rejects_invalid_objects():
    food = Food(
        id=1,
        name="Arroz",
        nutrition_per_100g=Nutrition(130, 3, 28, 0.5),
    )

    meal = Meal(
        id=None,
        name="Arroz",
        meal_type=MealType.DETAILED,
        _food_logs=[create_food_log(food, 100)],
        created_at=datetime.now(),
    )

    with pytest.raises(TypeError):
        meal.add_food_log("no es un FoodLog")


def test_remove_food_log_updates_meal_nutrition():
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

    meal = Meal(
        id=None,
        name="Arroz con pollo",
        meal_type=MealType.DETAILED,
        _food_logs=[rice_log, chicken_log],
        created_at=datetime.now(),
    )

    meal.remove_food_log(chicken_log)

    assert len(meal.food_logs) == 1
    assert meal.nutrition == rice_log.nutrition


def test_remove_food_log_rejects_estimated_meals():
    meal = Meal(
        id=None,
        name="Comida estimada",
        meal_type=MealType.ESTIMATED,
        initial_nutrition=Nutrition(500, 30, 50, 15),
        created_at=datetime.now(),
    )

    with pytest.raises(ValueError):
        meal.remove_food_log("invalid")


def test_remove_food_log_rejects_last_food_log():
    food = Food(
        id=1,
        name="Arroz",
        nutrition_per_100g=Nutrition(130, 3, 28, 0.5),
    )
    food_log = create_food_log(food, 100)

    meal = Meal(
        id=None,
        name="Arroz",
        meal_type=MealType.DETAILED,
        _food_logs=[food_log],
        created_at=datetime.now(),
    )

    with pytest.raises(ValueError):
        meal.remove_food_log(food_log)

    assert len(meal.food_logs) == 1


def test_remove_food_log_rejects_unknown_food_log():
    food = Food(
        id=1,
        name="Arroz",
        nutrition_per_100g=Nutrition(130, 3, 28, 0.5),
    )
    chicken = Food(
        id=2,
        name="Pollo",
        nutrition_per_100g=Nutrition(165, 31, 0, 3.6),
    )

    rice_log = create_food_log(food, 100)
    chicken_log = create_food_log(chicken, 100)

    meal = Meal(
        id=None,
        name="Arroz",
        meal_type=MealType.DETAILED,
        _food_logs=[rice_log],
        created_at=datetime.now(),
    )

    with pytest.raises(ValueError):
        meal.remove_food_log(chicken_log)

    assert len(meal.food_logs) == 1


def test_update_food_log_updates_quantity_and_nutrition():
    rice = Food(
        id=1,
        name="Arroz",
        nutrition_per_100g=Nutrition(130, 3, 28, 0.5)
    )

    rice_log = create_food_log(rice, 150)

    meal = Meal(
        id=None,
        name="Comida",
        meal_type=MealType.DETAILED,
        _food_logs=[rice_log],
        created_at=datetime.now()
    )

    meal.update_food_log(rice_log, rice, 200)

    assert meal.food_logs[0].quantity_g == 200
    assert meal.food_logs[0].nutrition == Nutrition(260, 6, 56, 1)
    assert meal.nutrition == Nutrition(260, 6, 56, 1)


def test_update_food_log_rejects_estimated_meals():
    meal = Meal(
        id=None,
        name="Comida estimada",
        meal_type=MealType.ESTIMATED,
        initial_nutrition=Nutrition(500, 30, 50, 15),
        created_at=datetime.now()
    )

    with pytest.raises(ValueError):
        meal.update_food_log(None, None, 200)


def test_update_food_log_rejects_different_food():
    rice = Food(1, "Arroz", Nutrition(130, 3, 28, 0.5))
    chicken = Food(2, "Pollo", Nutrition(165, 31, 0, 3.6))

    rice_log = create_food_log(rice, 150)

    meal = Meal(
        id=None,
        name="Comida",
        meal_type=MealType.DETAILED,
        _food_logs=[rice_log],
        created_at=datetime.now()
    )

    with pytest.raises(ValueError):
        meal.update_food_log(rice_log, chicken, 200)

    assert meal.food_logs[0] == rice_log


def test_update_food_log_rejects_invalid_quantity():
    rice = Food(1, "Arroz", Nutrition(130, 3, 28, 0.5))
    rice_log = create_food_log(rice, 150)

    meal = Meal(
        id=None,
        name="Comida",
        meal_type=MealType.DETAILED,
        _food_logs=[rice_log],
        created_at=datetime.now()
    )

    with pytest.raises(ValueError):
        meal.update_food_log(rice_log, rice, -50)

    assert meal.food_logs[0] == rice_log


def test_meal_nutrition_cannot_be_assigned_directly():
    meal = Meal(
        id=None,
        name="Comida estimada",
        meal_type=MealType.ESTIMATED,
        initial_nutrition=Nutrition(500, 30, 60, 15),
        created_at=datetime.now(),
    )

    with pytest.raises(AttributeError):
        meal.nutrition = Nutrition(500, 30, 60, 15)
