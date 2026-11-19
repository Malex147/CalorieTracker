import pytest

from datetime import datetime

from calorie_tracker.domain.exceptions import FoodInUseError
from calorie_tracker.domain.food import Food, FoodLog
from calorie_tracker.domain.meal import Meal, MealType
from calorie_tracker.domain.nutrition import Nutrition
from calorie_tracker.domain.nutrition_calculations import create_food_log

from calorie_tracker.infrastructure.database_provider import DatabaseProvider
from calorie_tracker.infrastructure.init_db import initialize_database
from calorie_tracker.infrastructure.repositories.food_repository import FoodRepository


def test_save_food(tmp_path):
    database_provider = DatabaseProvider(tmp_path / "test.db")
    initialize_database(database_provider)

    repository = FoodRepository(database_provider)

    food = Food(
        id=None,
        name="Chicken breast",
        nutrition_per_100g=Nutrition(
            calories=165,
            protein=31,
            carbohydrates=0,
            fats=3.6,
        ),
    )

    saved_food = repository.save(food)

    assert saved_food.id is not None
    assert saved_food.name == food.name
    assert saved_food.nutrition_per_100g == food.nutrition_per_100g

    assert food.id is None

    with database_provider.connection() as connection:
        row = connection.execute(
            "SELECT * FROM foods WHERE id = ?",
            (saved_food.id,),
        ).fetchone()

    assert row is not None
    assert row["name"] == food.name
    assert row["calories"] == food.nutrition_per_100g.calories
    assert row["protein"] == food.nutrition_per_100g.protein
    assert row["carbohydrates"] == food.nutrition_per_100g.carbohydrates
    assert row["fats"] == food.nutrition_per_100g.fats


def test_get_by_id_returns_food(tmp_path):
    # Arrange
    database_provider = DatabaseProvider(tmp_path / "test.db")
    initialize_database(database_provider)
    repository = FoodRepository(database_provider)

    food = Food(
        id=None,
        name="Chicken breast",
        nutrition_per_100g=Nutrition(
            calories=165,
            protein=31,
            carbohydrates=0,
            fats=3.6,
        ),
    )

    saved_food = repository.save(food)

    # Act
    retrieved_food = repository.get_by_id(saved_food.id)

    # Assert
    assert retrieved_food is not None
    assert retrieved_food.id == saved_food.id
    assert retrieved_food.name == saved_food.name
    assert retrieved_food.nutrition_per_100g == saved_food.nutrition_per_100g


def test_get_by_id_returns_none_when_food_does_not_exist(tmp_path):
    # Arrange
    database_provider = DatabaseProvider(tmp_path / "test.db")
    initialize_database(database_provider)
    repository = FoodRepository(database_provider)

    # Act
    retrieved_food = repository.get_by_id(999)

    # Assert
    assert retrieved_food is None


def test_get_all_returns_all_foods(tmp_path):
    # Arrange
    database_provider = DatabaseProvider(tmp_path / "test.db")
    initialize_database(database_provider)
    repository = FoodRepository(database_provider)

    foods = [
        Food(
            id=None,
            name="Chicken breast",
            nutrition_per_100g=Nutrition(165, 31, 0, 3.6),
        ),
        Food(
            id=None,
            name="Rice",
            nutrition_per_100g=Nutrition(130, 2.7, 28, 0.3),
        ),
    ]

    saved_foods = [repository.save(food) for food in foods]

    # Act
    retrieved_foods = repository.get_all()

    # Assert
    assert len(retrieved_foods) == 2
    assert [food.name for food in retrieved_foods] == [
        "Chicken breast",
        "Rice",
    ]

    for saved, retrieved in zip(saved_foods, retrieved_foods):
        assert retrieved.id == saved.id
        assert retrieved.name == saved.name
        assert retrieved.nutrition_per_100g == saved.nutrition_per_100g


def test_get_all_returns_empty_list_when_no_foods_exist(tmp_path):
    # Arrange
    database_provider = DatabaseProvider(tmp_path / "test.db")
    initialize_database(database_provider)
    repository = FoodRepository(database_provider)

    # Act
    retrieved_foods = repository.get_all()

    # Assert
    assert retrieved_foods == []


def test_update_food(tmp_path):
    # Arrange
    database_provider = DatabaseProvider(tmp_path / "test.db")
    initialize_database(database_provider)
    repository = FoodRepository(database_provider)

    original_food = Food(
        id=None,
        name="Chicken breast",
        nutrition_per_100g=Nutrition(165, 31, 0, 3.6),
    )
    saved_food = repository.save(original_food)

    updated_food = Food(
        id=saved_food.id,
        name="Chicken breast grilled",
        nutrition_per_100g=Nutrition(190, 32, 0, 5),
    )

    # Act
    result = repository.update(updated_food)

    # Assert
    assert result == updated_food

    retrieved_food = repository.get_by_id(saved_food.id)
    assert retrieved_food == updated_food


def test_update_food_returns_none_when_food_does_not_exist(tmp_path):
    # Arrange
    database_provider = DatabaseProvider(tmp_path / "test.db")
    initialize_database(database_provider)
    repository = FoodRepository(database_provider)

    food = Food(
        id=999,
        name="Unknown food",
        nutrition_per_100g=Nutrition(100, 10, 5, 2),
    )

    # Act
    result = repository.update(food)

    # Assert
    assert result is None


def test_update_food_returns_none_when_food_has_no_id(tmp_path):
    # Arrange
    database_provider = DatabaseProvider(tmp_path / "test.db")
    initialize_database(database_provider)
    repository = FoodRepository(database_provider)

    food = Food(
        id=None,
        name="New food",
        nutrition_per_100g=Nutrition(100, 10, 5, 2),
    )

    # Act
    result = repository.update(food)

    # Assert
    assert result is None


def test_delete_food(tmp_path):
    # Arrange
    database_provider = DatabaseProvider(tmp_path / "test.db")
    initialize_database(database_provider)
    repository = FoodRepository(database_provider)

    food = Food(
        id=None,
        name="Chicken breast",
        nutrition_per_100g=Nutrition(165, 31, 0, 3.6),
    )
    saved_food = repository.save(food)

    # Act
    result = repository.delete(saved_food.id)

    # Assert
    assert result is True
    assert repository.get_by_id(saved_food.id) is None


def test_delete_food_returns_false_when_food_does_not_exist(tmp_path):
    # Arrange
    database_provider = DatabaseProvider(tmp_path / "test.db")
    initialize_database(database_provider)
    repository = FoodRepository(database_provider)

    # Act
    result = repository.delete(999)

    # Assert
    assert result is False


def test_delete_food_raises_error_when_food_is_used(tmp_path):
    # Arrange
    database_provider = DatabaseProvider(tmp_path / "test.db")
    initialize_database(database_provider)
    repository = FoodRepository(database_provider)

    food = Food(
        id=None,
        name="Chicken breast",
        nutrition_per_100g=Nutrition(165, 31, 0, 3.6),
    )
    saved_food = repository.save(food)

    food_log = create_food_log(saved_food, 100)

    meal = Meal(
        id=None,
        name="Lunch",
        meal_type=MealType.DETAILED,
        created_at=datetime.now(),
        _food_logs=[food_log],
    )

    # Act & Assert
    with database_provider.connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO meals (
                name, meal_type, created_at,
                calories, protein, carbohydrates, fats
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                meal.name,
                meal.meal_type.value,
                meal.created_at.isoformat(),
                meal.nutrition.calories,
                meal.nutrition.protein,
                meal.nutrition.carbohydrates,
                meal.nutrition.fats,
            ),
        )

        meal_id = cursor.lastrowid

        connection.execute(
            """
            INSERT INTO food_logs (
                meal_id, food_id, quantity_g,
                calories, protein, carbohydrates, fats
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                meal_id,
                saved_food.id,
                food_log.quantity_g,
                food_log.nutrition.calories,
                food_log.nutrition.protein,
                food_log.nutrition.carbohydrates,
                food_log.nutrition.fats,
            ),
        )

    with pytest.raises(FoodInUseError):
        repository.delete(saved_food.id)

    # Comprobamos que el alimento sigue existiendo
    assert repository.get_by_id(saved_food.id) is not None