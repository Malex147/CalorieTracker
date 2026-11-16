from enum import Enum
from datetime import datetime
from dataclasses import dataclass, field, InitVar

from calorie_tracker.domain.nutrition import Nutrition
from calorie_tracker.domain.food import Food, FoodLog
from calorie_tracker.domain.nutrition_calculations import (
    calculate_nutrition_from_food_logs,
    create_food_log,
)


class MealType(Enum):
    DETAILED = "detailed"
    ESTIMATED = "estimated"


@dataclass
class Meal:
    id: int | None
    name: str
    meal_type: MealType
    created_at: datetime
    initial_nutrition: InitVar[Nutrition | None] = None

    _nutrition: Nutrition | None = field(default=None, init=False, repr=False)
    _food_logs: list[FoodLog] = field(default_factory=list, repr=False)

    @property
    def nutrition(self) -> Nutrition | None:
        return self._nutrition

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
        self._nutrition = new_nutrition

    def __post_init__(self, initial_nutrition):
        if not isinstance(self.meal_type, MealType):
            raise ValueError("Invalid meal type")

        if not isinstance(initial_nutrition, Nutrition):
            raise TypeError("Expected a Nutrition instance")

        if self.meal_type == MealType.DETAILED:
            if not self.food_logs:
                raise ValueError(
                    "Detailed meals must contain at least one food log"
                )

            if initial_nutrition is not None:
                raise ValueError(
                    "Detailed meals cannot receive manual nutrition"
                )

            self._nutrition = calculate_nutrition_from_food_logs(
                self.food_logs
            )

        elif self.meal_type == MealType.ESTIMATED:
            if self.food_logs:
                raise ValueError(
                    "Estimated meals cannot contain food logs"
                )

            if initial_nutrition is None:
                raise ValueError(
                    "Estimated meals must have nutritional information"
                )
            self._nutrition = initial_nutrition

    def remove_food_log(self, food_log: FoodLog):
        if self.meal_type != MealType.DETAILED:
            raise ValueError("Cannot remove food logs from estimated meals")

        if not isinstance(food_log, FoodLog):
            raise TypeError("Expected a FoodLog instance")

        if food_log not in self._food_logs:
            raise ValueError("Food log does not belong to this meal")

        if len(self._food_logs) == 1:
            raise ValueError("Detailed meals must contain at least one food log")

        self._food_logs.remove(food_log)
        self._update_nutrition()

    def _update_nutrition(self):
        self._nutrition = calculate_nutrition_from_food_logs(
            self._food_logs
        )

    def update_food_log(
        self,
        food_log: FoodLog,
        food: Food,
        new_quantity_g: float,
    ):
        if self.meal_type != MealType.DETAILED:
            raise ValueError("Cannot update food logs in estimated meals")

        if not isinstance(food_log, FoodLog):
            raise TypeError("Expected a FoodLog instance")

        if not isinstance(food, Food):
            raise TypeError("Expected a Food instance")

        if food_log not in self._food_logs:
            raise ValueError("Food log does not belong to this meal")

        if food.id != food_log.food_id:
            raise ValueError("Food does not match the food log")

        updated_food_log = create_food_log(food, new_quantity_g)

        index = self._food_logs.index(food_log)
        self._food_logs[index] = updated_food_log

        self._update_nutrition()
