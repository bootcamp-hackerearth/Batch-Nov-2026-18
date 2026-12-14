trainees = [
    {"name": "Charlie", "score": 78, "city": "Mumbai"},
    {"name": "Alice", "score": 92, "city": "Chennai"},
    {"name": "Bob", "score": 55, "city": "Chennai"},
    {"name": "Diana", "score": 92, "city": "Bangalore"},
    {"name": "Eve", "score": 67, "city": "Mumbai"},
]

original_names = [trainee["name"] for trainee in trainees]

# 1. sort() mutates a copy in place; trainees stays intact for later steps.
by_score_desc = trainees.copy()
by_score_desc.sort(key=lambda trainee: trainee["score"], reverse=True)

# 2. sorted() returns a new list and does not touch trainees.
by_name_asc = sorted(trainees, key=lambda trainee: trainee["name"])
names_after_sorting = [trainee["name"] for trainee in trainees]

# 3. Highest score first; ties broken by name ascending.
by_score_then_name = sorted(
    trainees, key=lambda trainee: (-trainee["score"], trainee["name"])
)

# 4. City ascending, highest score first inside each city.
by_city_then_score = sorted(
    trainees, key=lambda trainee: (trainee["city"], -trainee["score"])
)

# 5. Leaderboard built from the score-desc, name-asc ordering.
leaderboard = [
    f"Rank {rank}: {trainee['name']} -- {trainee['score']} ({trainee['city']})"
    for rank, trainee in enumerate(by_score_then_name, start=1)
]


def main() -> None:
    print("1. score descending (sort in place):")
    print(f"   {by_score_desc}")

    print("2. name ascending (sorted, original intact):")
    print(f"   {by_name_asc}")
    print(f"   original unchanged: {names_after_sorting == original_names}")

    print("3. score descending, name ascending for ties:")
    print(f"   {by_score_then_name}")

    print("4. city ascending, score descending within each city:")
    print(f"   {by_city_then_score}")

    print("5. leaderboard:")
    for line in leaderboard:
        print(f"   {line}")


if __name__ == "__main__":
    main()
