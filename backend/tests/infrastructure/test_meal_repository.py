import pytest
import sqlite3

from datetime import datetime

from calorie_tracker.domain.food import Food, FoodLog
from calorie_tracker.domain.meal import Meal, MealType
from calorie_tracker.domain.nutrition import Nutrition
from calorie_tracker.domain.nutrition_calculations import create_food_log
from calorie_tracker.infrastructure.database_provider import DatabaseProvider
from calorie_tracker.infrastructure.init_db import initialize_database
from calorie_tracker.infrastructure.repositories.food_repository import FoodRepository
from calorie_tracker.infrastructure.repositories.meal_repository import MealRepository


def test_save_detailed_meal(tmp_path):
    # Arrange
    database_provider = DatabaseProvider(tmp_path / "test.db")
    initialize_database(database_provider)

    food_repository = FoodRepository(database_provider)
    meal_repository = MealRepository(database_provider)

    chicken = food_repository.save(
        Food(
            id=None,
            name="Chicken breast",
            nutrition_per_100g=Nutrition(165, 31, 0, 3.6),
        )
    )

    rice = food_repository.save(
        Food(
            id=None,
            name="Rice",
            nutrition_per_100g=Nutrition(130, 2.7, 28, 0.3),
        )
    )

    chicken_log = create_food_log(chicken, 150)
    rice_log = create_food_log(rice, 200)

    meal = Meal(
        id=None,
        name="Lunch",
        meal_type=MealType.DETAILED,
        created_at=datetime.now(),
        _food_logs=[chicken_log, rice_log],
    )

    # Act
    saved_meal = meal_repository.save(meal)

    # Assert: identificadores
    assert saved_meal.id is not None
    assert len(saved_meal.food_logs) == 2

    assert all(log.id is not None for log in saved_meal.food_logs)

    # Assert: datos del dominio
    assert saved_meal.name == meal.name
    assert saved_meal.meal_type == meal.meal_type
    assert saved_meal.nutrition == meal.nutrition

    # Assert: el objeto original no se ha modificado
    assert meal.id is None
    assert all(log.id is None for log in meal.food_logs)

    # Assert: persistencia en SQLite
    with database_provider.connection() as connection:
        meal_row = connection.execute(
            "SELECT * FROM meals WHERE id = ?",
            (saved_meal.id,),
        ).fetchone()

        food_log_rows = connection.execute(
            "SELECT * FROM food_logs WHERE meal_id = ?",
            (saved_meal.id,),
        ).fetchall()

    assert meal_row is not None
    assert meal_row["name"] == meal.name
    assert len(food_log_rows) == 2

    assert {row["food_id"] for row in food_log_rows} == {
        chicken.id,
        rice.id,
    }


def test_save_estimated_meal(tmp_path):
    # Arrange
    database_provider = DatabaseProvider(tmp_path / "test.db")
    initialize_database(database_provider)

    meal_repository = MealRepository(database_provider)

    estimated_nutrition = Nutrition(
        calories=750,
        protein=35,
        carbohydrates=90,
        fats=25,
    )

    meal = Meal(
        id=None,
        name="Restaurant lunch",
        meal_type=MealType.ESTIMATED,
        created_at=datetime.now(),
        initial_nutrition=estimated_nutrition,
    )

    # Act
    saved_meal = meal_repository.save(meal)

    # Assert
    assert saved_meal.id is not None
    assert saved_meal.name == meal.name
    assert saved_meal.meal_type == MealType.ESTIMATED
    assert saved_meal.nutrition == estimated_nutrition
    assert saved_meal.food_logs == ()

    # El objeto original permanece intacto
    assert meal.id is None

    # Comprobamos la persistencia
    with database_provider.connection() as connection:
        meal_row = connection.execute(
            "SELECT * FROM meals WHERE id = ?",
            (saved_meal.id,),
        ).fetchone()

        food_log_rows = connection.execute(
            "SELECT * FROM food_logs WHERE meal_id = ?",
            (saved_meal.id,),
        ).fetchall()

    assert meal_row is not None
    assert meal_row["meal_type"] == "estimated"
    assert meal_row["calories"] == estimated_nutrition.calories
    assert meal_row["protein"] == estimated_nutrition.protein
    assert len(food_log_rows) == 0


def test_save_meal_rolls_back_when_food_log_fails(tmp_path):
    # Arrange
    database_provider = DatabaseProvider(tmp_path / "test.db")
    initialize_database(database_provider)

    meal_repository = MealRepository(database_provider)

    invalid_food_log = FoodLog(
        id=None,
        food_id=999,
        quantity_g=100,
        nutrition=Nutrition(165, 31, 0, 3.6),
    )

    meal = Meal(
        id=None,
        name="Invalid lunch",
        meal_type=MealType.DETAILED,
        created_at=datetime.now(),
        _food_logs=[invalid_food_log],
    )

    # Act & Assert
    with pytest.raises(sqlite3.IntegrityError):
        meal_repository.save(meal)

    # Comprobamos que la comida tampoco se ha guardado
    with database_provider.connection() as connection:
        meal_rows = connection.execute(
            "SELECT * FROM meals"
        ).fetchall()

        food_log_rows = connection.execute(
            "SELECT * FROM food_logs"
        ).fetchall()

    assert len(meal_rows) == 0
    assert len(food_log_rows) == 0


def test_get_by_id_returns_detailed_meal(tmp_path):
    # Arrange
    database_provider = DatabaseProvider(tmp_path / "test.db")
    initialize_database(database_provider)

    food_repository = FoodRepository(database_provider)
    meal_repository = MealRepository(database_provider)

    food = food_repository.save(
        Food(
            id=None,
            name="Chicken",
            nutrition_per_100g=Nutrition(
                calories=165,
                protein=31,
                carbohydrates=0,
                fats=3.6,
            ),
        )
    )

    meal = Meal(
        id=None,
        name="Lunch",
        meal_type=MealType.DETAILED,
        created_at=datetime.now(),
        _food_logs=[
            FoodLog(
                id=None,
                food_id=food.id,
                quantity_g=150,
                nutrition=Nutrition(
                    calories=247.5,
                    protein=46.5,
                    carbohydrates=0,
                    fats=5.4,
                ),
            )
        ],
    )

    saved_meal = meal_repository.save(meal)

    retrieved_meal = meal_repository.get_by_id(saved_meal.id)

    assert retrieved_meal is not None
    assert retrieved_meal.id == saved_meal.id
    assert retrieved_meal.name == "Lunch"
    assert retrieved_meal.meal_type == MealType.DETAILED
    assert retrieved_meal.created_at == meal.created_at
    assert len(retrieved_meal.food_logs) == 1
    assert retrieved_meal.food_logs[0].food_id == food.id
    assert retrieved_meal.food_logs[0].quantity_g == 150
    assert retrieved_meal.nutrition == meal.nutrition


def test_get_by_id_returns_estimated_meal(tmp_path):
    # Arrange
    database_provider = DatabaseProvider(tmp_path / "test.db")
    initialize_database(database_provider)

    meal_repository = MealRepository(database_provider)

    estimated_nutrition = Nutrition(750, 35, 90, 25)

    meal = Meal(
        id=None,
        name="Restaurant lunch",
        meal_type=MealType.ESTIMATED,
        created_at=datetime.now(),
        initial_nutrition=estimated_nutrition,
    )

    saved_meal = meal_repository.save(meal)

    # Act
    retrieved_meal = meal_repository.get_by_id(saved_meal.id)

    # Assert
    assert retrieved_meal is not None
    assert retrieved_meal.id == saved_meal.id
    assert retrieved_meal.name == meal.name
    assert retrieved_meal.meal_type == MealType.ESTIMATED
    assert retrieved_meal.created_at == meal.created_at
    assert retrieved_meal.nutrition == estimated_nutrition
    assert retrieved_meal.food_logs == ()


def test_get_by_id_returns_none_when_meal_does_not_exist(tmp_path):
    # Arrange
    database_provider = DatabaseProvider(tmp_path / "test.db")
    initialize_database(database_provider)

    meal_repository = MealRepository(database_provider)

    # Act
    retrieved_meal = meal_repository.get_by_id(999)

    # Assert
    assert retrieved_meal is None


def test_get_all_returns_all_meals(tmp_path):
    # Arrange
    database_provider = DatabaseProvider(tmp_path / "test.db")
    initialize_database(database_provider)

    food_repository = FoodRepository(database_provider)
    meal_repository = MealRepository(database_provider)

    food = food_repository.save(
        Food(
            id=None,
            name="Chicken",
            nutrition_per_100g=Nutrition(165, 31, 0, 3.6),
        )
    )

    detailed_meal = Meal(
        id=None,
        name="Lunch",
        meal_type=MealType.DETAILED,
        created_at=datetime(2026, 1, 1, 14, 0),
        _food_logs=[create_food_log(food, 150)],
    )

    estimated_meal = Meal(
        id=None,
        name="Dinner",
        meal_type=MealType.ESTIMATED,
        created_at=datetime(2026, 1, 1, 20, 0),
        initial_nutrition=Nutrition(700, 40, 80, 20),
    )

    meal_repository.save(detailed_meal)
    meal_repository.save(estimated_meal)

    # Act
    meals = meal_repository.get_all()

    # Assert
    assert len(meals) == 2
    assert {meal.name for meal in meals} == {"Lunch", "Dinner"}
    assert {meal.meal_type for meal in meals} == {
        MealType.DETAILED,
        MealType.ESTIMATED,
    }


def test_get_all_returns_empty_list_when_no_meals_exist(tmp_path):
    # Arrange
    database_provider = DatabaseProvider(tmp_path / "test.db")
    initialize_database(database_provider)

    meal_repository = MealRepository(database_provider)

    # Act
    meals = meal_repository.get_all()

    # Assert
    assert meals == []


def test_update_detailed_meal(tmp_path):
    # Arrange
    database_provider = DatabaseProvider(tmp_path / "test.db")
    initialize_database(database_provider)

    food_repository = FoodRepository(database_provider)
    meal_repository = MealRepository(database_provider)

    food = food_repository.save(
        Food(
            id=None,
            name="Chicken",
            nutrition_per_100g=Nutrition(165, 31, 0, 3.6),
        )
    )

    original_meal = Meal(
        id=None,
        name="Lunch",
        meal_type=MealType.DETAILED,
        created_at=datetime.now(),
        _food_logs=[create_food_log(food, 100)],
    )

    saved_meal = meal_repository.save(original_meal)

    updated_meal = Meal(
        id=saved_meal.id,
        name="Updated lunch",
        meal_type=MealType.DETAILED,
        created_at=saved_meal.created_at,
        _food_logs=[create_food_log(food, 200)],
    )

    # Act
    result = meal_repository.update(updated_meal)

    # Assert
    assert result is not None
    assert result.id == saved_meal.id
    assert result.name == "Updated lunch"
    assert len(result.food_logs) == 1
    assert result.food_logs[0].quantity_g == 200
    assert result.nutrition == create_food_log(food, 200).nutrition

    # Comprobamos que se ha actualizado en SQLite.
    retrieved_meal = meal_repository.get_by_id(saved_meal.id)

    assert retrieved_meal is not None
    assert retrieved_meal.name == "Updated lunch"
    assert retrieved_meal.food_logs[0].quantity_g == 200


def test_update_estimated_meal(tmp_path):
    # Arrange
    database_provider = DatabaseProvider(tmp_path / "test.db")
    initialize_database(database_provider)

    meal_repository = MealRepository(database_provider)

    original_meal = Meal(
        id=None,
        name="Restaurant lunch",
        meal_type=MealType.ESTIMATED,
        created_at=datetime.now(),
        initial_nutrition=Nutrition(700, 30, 80, 25),
    )

    saved_meal = meal_repository.save(original_meal)

    new_nutrition = Nutrition(850, 40, 100, 30)

    updated_meal = Meal(
        id=saved_meal.id,
        name="Updated restaurant lunch",
        meal_type=MealType.ESTIMATED,
        created_at=saved_meal.created_at,
        initial_nutrition=new_nutrition,
    )

    # Act
    result = meal_repository.update(updated_meal)

    # Assert
    assert result is not None
    assert result.id == saved_meal.id
    assert result.name == "Updated restaurant lunch"
    assert result.nutrition == new_nutrition
    assert result.food_logs == ()

    retrieved_meal = meal_repository.get_by_id(saved_meal.id)

    assert retrieved_meal is not None
    assert retrieved_meal.nutrition == new_nutrition


def test_update_returns_none_when_meal_does_not_exist(tmp_path):
    # Arrange
    database_provider = DatabaseProvider(tmp_path / "test.db")
    initialize_database(database_provider)

    meal_repository = MealRepository(database_provider)

    meal = Meal(
        id=999,
        name="Lunch",
        meal_type=MealType.ESTIMATED,
        created_at=datetime.now(),
        initial_nutrition=Nutrition(700, 30, 80, 25),
    )

    # Act
    result = meal_repository.update(meal)

    # Assert
    assert result is None


def test_update_returns_none_when_meal_id_is_none(tmp_path):
    # Arrange
    database_provider = DatabaseProvider(tmp_path / "test.db")
    initialize_database(database_provider)

    meal_repository = MealRepository(database_provider)

    meal = Meal(
        id=None,
        name="Lunch",
        meal_type=MealType.ESTIMATED,
        created_at=datetime.now(),
        initial_nutrition=Nutrition(700, 30, 80, 25),
    )

    # Act
    result = meal_repository.update(meal)

    # Assert
    assert result is None


def test_update_meal_rolls_back_when_food_log_fails(tmp_path):
    # Arrange
    database_provider = DatabaseProvider(tmp_path / "test.db")
    initialize_database(database_provider)

    food_repository = FoodRepository(database_provider)
    meal_repository = MealRepository(database_provider)

    food = food_repository.save(
        Food(
            id=None,
            name="Chicken",
            nutrition_per_100g=Nutrition(165, 31, 0, 3.6),
        )
    )

    original_meal = Meal(
        id=None,
        name="Lunch",
        meal_type=MealType.DETAILED,
        created_at=datetime.now(),
        _food_logs=[create_food_log(food, 100)],
    )

    saved_meal = meal_repository.save(original_meal)

    invalid_food_log = FoodLog(
        id=None,
        food_id=999,
        quantity_g=200,
        nutrition=Nutrition(330, 62, 0, 7.2),
    )

    updated_meal = Meal(
        id=saved_meal.id,
        name="Updated lunch",
        meal_type=MealType.DETAILED,
        created_at=saved_meal.created_at,
        _food_logs=[invalid_food_log],
    )

    # Act & Assert
    with pytest.raises(sqlite3.IntegrityError):
        meal_repository.update(updated_meal)

    # La comida original debe permanecer intacta.
    retrieved_meal = meal_repository.get_by_id(saved_meal.id)

    assert retrieved_meal is not None
    assert retrieved_meal.name == "Lunch"
    assert len(retrieved_meal.food_logs) == 1
    assert retrieved_meal.food_logs[0].food_id == food.id
    assert retrieved_meal.food_logs[0].quantity_g == 100


def test_delete_existing_meal(tmp_path):
    # Arrange
    database_provider = DatabaseProvider(tmp_path / "test.db")
    initialize_database(database_provider)

    food_repository = FoodRepository(database_provider)
    meal_repository = MealRepository(database_provider)

    food = food_repository.save(
        Food(
            id=None,
            name="Chicken",
            nutrition_per_100g=Nutrition(165, 31, 0, 3.6),
        )
    )

    meal = Meal(
        id=None,
        name="Lunch",
        meal_type=MealType.DETAILED,
        created_at=datetime.now(),
        _food_logs=[create_food_log(food, 150)],
    )

    saved_meal = meal_repository.save(meal)

    # Act
    result = meal_repository.delete(saved_meal.id)

    # Assert
    assert result is True
    assert meal_repository.get_by_id(saved_meal.id) is None

    with database_provider.connection() as connection:
        food_log_rows = connection.execute(
            "SELECT * FROM food_logs WHERE meal_id = ?",
            (saved_meal.id,),
        ).fetchall()

    assert len(food_log_rows) == 0

    # El alimento original debe seguir existiendo.
    assert food_repository.get_by_id(food.id) is not None


def test_delete_returns_false_when_meal_does_not_exist(tmp_path):
    # Arrange
    database_provider = DatabaseProvider(tmp_path / "test.db")
    initialize_database(database_provider)

    meal_repository = MealRepository(database_provider)

    # Act
    result = meal_repository.delete(999)

    # Assert
    assert result is False


def test_save_raises_error_when_meal_already_has_id(tmp_path):
    # Arrange
    database_provider = DatabaseProvider(tmp_path / "test.db")
    initialize_database(database_provider)

    meal_repository = MealRepository(database_provider)

    meal = Meal(
        id=1,
        name="Lunch",
        meal_type=MealType.ESTIMATED,
        created_at=datetime.now(),
        initial_nutrition=Nutrition(700, 30, 80, 25),
    )

    # Act & Assert
    with pytest.raises(ValueError):
        meal_repository.save(meal)


