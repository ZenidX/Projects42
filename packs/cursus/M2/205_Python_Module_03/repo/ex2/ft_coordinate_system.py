import math


def get_player_pos() -> tuple[float, float, float]:
    """Ask for 'x,y,z' until the input is valid and return it as a tuple."""
    while True:
        text = input("Enter new coordinates as floats in format 'x,y,z': ")
        try:
            x, y, z = text.split(",")
        except ValueError:
            print("Invalid syntax")
            continue
        part = ""
        values = []
        try:
            for raw in (x, y, z):
                part = raw.strip()
                values.append(float(part))
        except ValueError as error:
            print(f"Error on parameter '{part}': {error}")
            continue
        return (values[0], values[1], values[2])


def distance(
    a: tuple[float, float, float], b: tuple[float, float, float]
) -> float:
    """Return the Euclidean distance between two 3D points."""
    x1, y1, z1 = a
    x2, y2, z2 = b
    return math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2 + (z2 - z1) ** 2)


def main() -> None:
    print("=== Game Coordinate System ===")
    print()
    print("Get a first set of coordinates")
    first = get_player_pos()
    print(f"Got a first tuple: {first}")
    print(f"It includes: X={first[0]}, Y={first[1]}, Z={first[2]}")
    print(f"Distance to center: {round(distance((0, 0, 0), first), 4)}")
    print()
    print("Get a second set of coordinates")
    second = get_player_pos()
    print(
        "Distance between the 2 sets of coordinates: "
        f"{round(distance(first, second), 4)}"
    )


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print()
        print("Input closed, bye!")
