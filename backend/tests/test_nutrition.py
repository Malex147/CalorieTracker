import pytest

from calorie_tracker.domain.nutrition import Nutrition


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
