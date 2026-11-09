from dataclasses import dataclass

def calculate_calories(
    protein: float,
    carbohydrates: float,
    fats: float
) -> float:

    if protein < 0 or carbohydrates < 0 or fats < 0:
        raise ValueError("Macronutrient quantities cannot be negative")

    return protein * 4 + carbohydrates * 4 + fats * 9

@dataclass
class Food:
    id: int
    name: str
    calories_per_100g: float
    protein_per_100g: float
    carbohydrates_per_100g: float
    fats_per_100g: float