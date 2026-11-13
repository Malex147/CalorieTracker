from dataclasses import dataclass
import math
from enum import Enum
from datetime import datetime
from dataclasses import dataclass, field

@dataclass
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
            calories = self.calories + other.calories,
            protein = self.protein + other.protein,
            carbohydrates = self.carbohydrates + other.carbohydrates,
            fats = self.fats + other.fats,
        )

@dataclass
class Food:
    id: int
    name: str
    nutrition_per_100g: Nutrition

    def __post_init__(self):
        if self.id <= 0:
            raise ValueError("Food ID must be positive")

        if not self.name.strip():
            raise ValueError("Food name cannot be empty")

@dataclass
class FoodLog:
    id: int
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

class MealType(Enum):
    DETAILED = "detailed"
    ESTIMATED = "estimated"

    from datetime import datetime

@dataclass
class Meal:
    id: int | None
    name: str
    meal_type: MealType
    created_at: datetime
    nutrition: Nutrition | None = None
    _food_logs: list[FoodLog] = field(
        default_factory=list,
        repr=False
    )

    @property
    def food_logs(self) -> tuple[FoodLog, ...]:
        return tuple(self._food_logs)

    def add_food_log(self, food_log: FoodLog):
        if self.meal_type != MealType.DETAILED:
            raise ValueError("Cannot add food logs to estimated meals")

        if not isinstance(food_log, FoodLog):
            raise TypeError("Expected a FoodLog instance")

        new_nutrition = self.nutrition + food_log.nutrition
        self._food_logs.append(food_log)
        self.nutrition = new_nutrition

    def __post_init__(self):
        if not isinstance(self.meal_type, MealType):
            raise ValueError("Invalid meal type")

        if self.meal_type == MealType.DETAILED:
            if not self.food_logs:
                raise ValueError(
                    "Detailed meals must contain at least one food log"
                )

            if self.nutrition is not None:
                raise ValueError(
                    "Detailed meals cannot receive manual nutrition"
                )

            self.nutrition = calculate_nutrition_from_food_logs(
                self.food_logs
            )

        elif self.meal_type == MealType.ESTIMATED:
            if self.food_logs:
                raise ValueError(
                    "Estimated meals cannot contain food logs"
                )

            if self.nutrition is None:
                raise ValueError(
                    "Estimated meals must have nutritional information"
                )

def calculate_calories(
    protein: float,
    carbohydrates: float,
    fats: float
) -> float:

    if protein < 0 or carbohydrates < 0 or fats < 0:
        raise ValueError("Macronutrient quantities cannot be negative")

    return protein * 4 + carbohydrates * 4 + fats * 9

def create_food_log(
    food: Food,
    quantity_g: float,
) -> FoodLog:

    if not math.isfinite(quantity_g) or quantity_g <= 0:
        raise ValueError("Food quantity must be finite and positive")

    factor = quantity_g / 100

    nutrition = Nutrition(
        calories=food.nutrition_per_100g.calories * factor,
        protein=food.nutrition_per_100g.protein * factor,
        carbohydrates=food.nutrition_per_100g.carbohydrates * factor,
        fats=food.nutrition_per_100g.fats * factor,
    )

    return FoodLog(
        id=None,
        food_id=food.id,
        quantity_g=quantity_g,
        nutrition=nutrition,
    )

def calculate_nutrition_from_food_logs(food_logs: list[FoodLog]) -> Nutrition: 
    total = Nutrition(0,0,0,0)
    for food in food_logs:
        total += food.nutrition

    return total

