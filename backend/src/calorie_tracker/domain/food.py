import math
from dataclasses import dataclass

from calorie_tracker.domain.nutrition import Nutrition


@dataclass
class Food:
    id: int | None
    name: str
    nutrition_per_100g: Nutrition

    def __post_init__(self):
        if self.id is not None and self.id <= 0:
            raise ValueError("Food ID must be positive")

        if not self.name.strip():
            raise ValueError("Food name cannot be empty")


@dataclass(frozen=True)
class FoodLog:
    id: int | None
    food_id: int
    quantity_g: float
    nutrition: Nutrition

    def __post_init__(self):
        if self.id is not None and self.id <= 0:
            raise ValueError("FoodLog ID must be positive")

        if self.food_id <= 0:
            raise ValueError("Food ID must be positive")

        if not math.isfinite(self.quantity_g) or self.quantity_g <= 0:
            raise ValueError("Food quantity must be finite and positive")
