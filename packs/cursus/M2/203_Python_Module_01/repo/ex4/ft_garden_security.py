class Plant:
    def __init__(self, name: str, height: float, age: int) -> None:
        self.name = name
        self._height = height
        self._age = age
        if height < 0 or age < 0:
            print(f"{self.name}: Error, height and age can't be negative")
            if height < 0:
                self._height = 0.0
            if age < 0:
                self._age = 0

    def set_height(self, height: float) -> None:
        if height >= 0:
            self._height = height
            print(f"Height updated: {self._height}cm")
        else:
            print(f"{self.name}: Error, height can't be negative")
            print("Height update rejected")

    def set_age(self, age: int) -> None:
        if age >= 0:
            self._age = age
            print(f"Age updated: {self._age} days")
        else:
            print(f"{self.name}: Error, age can't be negative")
            print("Age update rejected")

    def get_height(self) -> float:
        return (self._height)

    def get_age(self) -> int:
        return (self._age)

    def show(self) -> None:
        print(f"{self.name}: {self._height}cm, {self._age} days old")

    def grow(self, growth_amount: float) -> None:
        self._height = round(self._height + growth_amount, 1)
        self.age(1)

    def age(self, days: int) -> None:
        self._age += days


def main() -> None:
    print("=== Garden Security System ===")
    rose = Plant("Rose", 15.0, 10)
    print("Plant created: ", end="")
    rose.show()
    rose.set_height(25.0)
    rose.set_age(30)
    rose.set_height(-25.0)
    rose.set_age(-30)
    print("Current state: ", end="")
    rose.show()


if __name__ == "__main__":
    main()
