import pytest

from calorie_tracker.domain.nutrition import Nutrition
from calorie_tracker.domain.food import Food
from calorie_tracker.domain.nutrition_calculations import create_food_log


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
