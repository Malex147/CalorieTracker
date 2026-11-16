import pytest

from calorie_tracker.domain.nutrition import Nutrition
from calorie_tracker.domain.food import Food
from calorie_tracker.domain.nutrition_calculations import (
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
    fats,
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
@pytest.mark.parametrize(
    "parameter",
    ["protein", "carbohydrates", "fats"],
)
def test_calculate_calories_rejects_non_finite_values(
    invalid_value,
    parameter,
):
    macros = {
        "protein": 10,
        "carbohydrates": 20,
        "fats": 5,
    }

    macros[parameter] = invalid_value

    with pytest.raises(ValueError):
        calculate_calories(**macros)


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
