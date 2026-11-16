import math
from dataclasses import dataclass


@dataclass(frozen=True)
class Nutrition:
    calories: float
    protein: float
    carbohydrates: float
    fats: float

    def __post_init__(self):
        nutritional_values = [
            self.calories,
            self.protein,
            self.carbohydrates,
            self.fats,
        ]

        if not all(
            math.isfinite(value) and value >= 0
            for value in nutritional_values
        ):
            raise ValueError(
                "Nutritional values must be finite and non-negative"
            )

    def __add__(self, other):
        if not isinstance(other, Nutrition):
            raise TypeError("Nutrition must be added with another Nutrition")
        return Nutrition(
            calories=self.calories + other.calories,
            protein=self.protein + other.protein,
            carbohydrates=self.carbohydrates + other.carbohydrates,
            fats=self.fats + other.fats,
        )
