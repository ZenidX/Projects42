import sys


def main() -> None:
    print("=== Player Score Analytics ===")
    a = []
    i = 1
    while (i < len(sys.argv)):
        try:
            a.append(int(sys.argv[i]))
        except ValueError:
            print(f"Invalid parameter: '{sys.argv[i]}'")
        i = i + 1
    if a == []:
        print(
            "No scores provided. "
            "Usage: python3 ft_score_analytics.py <score1> <score2> ..."
        )
    else:
        print(f"Scores processed: {a}")
        print(f"Total players: {len(a)}")
        print(f"Total score: {sum(a)}")
        print(f"Average score: {sum(a) / len(a)}")
        print(f"High score: {max(a)}")
        print(f"Low score: {min(a)}")
        print(f"Score range: {max(a) - min(a)}")


if __name__ == "__main__":
    main()
