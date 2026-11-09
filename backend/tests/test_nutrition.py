import pytest

from calorie_tracker.nutrition import calculate_calories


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