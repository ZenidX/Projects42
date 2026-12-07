class Plant:
    def __init__(self) -> None:
        self.name = ""
        self.height = 0.0
        self.days = 0

    def show(self) -> None:
        print(f"{self.name}: {self.height}cm, {self.days} days old")

    def grow(self, growth_amount: float) -> None:
        self.height = round(self.height + growth_amount, 1)
        self.age(1)

    def age(self, days: int) -> None:
        self.days += days


def main() -> None:
    print("=== Garden Plant Growth ===")
    rose = Plant()
    rose.name = "Rose"
    rose.height = 25.0
    rose.days = 30
    start_height = rose.height
    rose.show()
    for day in range(1, 8):
        print(f"=== Day {day} ===")
        rose.grow(0.8)
        rose.show()
    print(f"Growth this week: {round(rose.height - start_height, 1)}cm")


if __name__ == "__main__":
    main()
