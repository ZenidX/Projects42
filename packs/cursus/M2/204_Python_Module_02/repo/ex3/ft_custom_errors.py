class GardenError(Exception):
    def __init__(self, message: str = "Unknown garden error") -> None:
        super().__init__(message)


class PlantError(GardenError):
    def __init__(self, message: str = "Unknown plant error") -> None:
        super().__init__(message)


class WaterError(GardenError):
    def __init__(self, message: str = "Unknown water error") -> None:
        super().__init__(message)


def test_plant_error() -> None:
    raise PlantError("The tomato plant is wilting!")


def test_water_error() -> None:
    raise WaterError("Not enough water in the tank!")


def test_garden_error(error: GardenError) -> None:
    raise error


def main() -> None:
    print("=== Custom Garden Errors Demo ===")
    print()
    print("Testing PlantError...")
    try:
        test_plant_error()
    except PlantError as error:
        print(f"Caught PlantError: {error}")
    print()
    print("Testing WaterError...")
    try:
        test_water_error()
    except WaterError as error:
        print(f"Caught WaterError: {error}")
    print()
    print("Testing catching all garden errors...")
    try:
        test_garden_error(PlantError("The tomato plant is wilting!"))
    except GardenError as error:
        print(f"Caught GardenError: {error}")
    try:
        test_garden_error(WaterError("Not enough water in the tank!"))
    except GardenError as error:
        print(f"Caught GardenError: {error}")
    print()
    print("All custom error types work correctly!")


if __name__ == "__main__":
    main()
