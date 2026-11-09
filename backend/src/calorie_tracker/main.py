from .nutrition import calculate_calories


def main():
    calories = calculate_calories(
        protein=30,
        carbohydrates=50,
        fats=10
    )

    print(f"Total calories: {calories} kcal")


if __name__ == "__main__":
    main()