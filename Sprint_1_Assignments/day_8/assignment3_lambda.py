STUDENTS = [
    {"name": "Alice", "grade": "A", "score": 92, "city": "Chennai"},
    {"name": "Bob", "grade": "C", "score": 55, "city": "Mumbai"},
    {"name": "Charlie", "grade": "B", "score": 78, "city": "Chennai"},
    {"name": "Diana", "grade": "A", "score": 88, "city": "Bangalore"},
    {"name": "Eve", "grade": "D", "score": 42, "city": "Mumbai"},
    {"name": "Frank", "grade": "B", "score": 85, "city": "Chennai"},
]


def main() -> None:
    print("1. score descending (sorted with a lambda key):")
    by_score = sorted(STUDENTS, key=lambda student: student["score"], reverse=True)
    for student in by_score:
        print(f"   {student['name']}: {student['score']}")

    print()
    print("2. city ascending, score descending (single tuple key):")
    by_city_score = sorted(
        STUDENTS, key=lambda student: (student["city"], -student["score"])
    )
    for student in by_city_score:
        print(f"   {student['city']:<10} {student['name']:<8} {student['score']}")

    print()
    print("3. highest and lowest score (max/min with a lambda key):")
    best = max(STUDENTS, key=lambda student: student["score"])
    worst = min(STUDENTS, key=lambda student: student["score"])
    print(f"   max -> {best['name']}: {best['score']}")
    print(f"   min -> {worst['name']}: {worst['score']}")

    print()
    print("4. grade 'A' or 'B' (filter with a lambda):")
    top_grades = list(filter(lambda student: student["grade"] in ("A", "B"), STUDENTS))
    for student in top_grades:
        print(f"   {student['name']}: {student['grade']} ({student['score']})")

    print()
    print("5. one-line map() summary, sorted by name:")
    print(
        sorted(
            map(
                lambda student: (
                    f"{student['name']}: {student['score']} ({student['grade']})"
                ),
                STUDENTS,
            ),
            key=lambda line: line,
        )
    )


if __name__ == "__main__":
    main()
