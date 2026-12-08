"""Day 8 Assignment 3: Lambda Expressions as Key and Functional Helpers."""

from collections.abc import Callable
from typing import Any

STUDENTS: list[dict[str, Any]] = [
    {'name': 'Alice', 'grade': 'A', 'score': 92, 'city': 'Chennai'},
    {'name': 'Bob', 'grade': 'C', 'score': 55, 'city': 'Mumbai'},
    {'name': 'Charlie', 'grade': 'B', 'score': 78, 'city': 'Chennai'},
    {'name': 'Diana', 'grade': 'A', 'score': 88, 'city': 'Bangalore'},
    {'name': 'Eve', 'grade': 'D', 'score': 42, 'city': 'Mumbai'},
    {'name': 'Frank', 'grade': 'B', 'score': 85, 'city': 'Chennai'},
]


def leaderboard(
    students: list[dict[str, Any]],
    *,
    key_func: Callable[[dict[str, Any]], Any],
    reverse: bool = False,
) -> list[dict[str, Any]]:
    """Stretch: reusable sorted view helper accepting any lambda key function."""
    return sorted(students, key=key_func, reverse=reverse)


def main() -> None:
    """Run all five lambda exercises plus the Stretch leaderboard helper."""
    # 1. Sort by score descending
    by_score = sorted(STUDENTS, key=lambda s: int(s['score']), reverse=True)
    print('1. By score desc ->', [(s['name'], s['score']) for s in by_score])

    # 2. Sort by city ascending, then score descending within each city
    by_city_score = sorted(STUDENTS, key=lambda s: (str(s['city']), -int(s['score'])))
    print(
        '2. By city asc, score desc ->',
        [(s['city'], s['name'], s['score']) for s in by_city_score],
    )

    # 3. Highest and lowest scorers via max() and min()
    highest = max(STUDENTS, key=lambda s: int(s['score']))
    lowest = min(STUDENTS, key=lambda s: int(s['score']))
    print('3. Highest / Lowest ->', highest['name'], '/', lowest['name'])

    # 4. Filter to grade A or B
    ab_students = list(filter(lambda s: s['grade'] in {'A', 'B'}, STUDENTS))
    print('4. Grade A or B ->', [s['name'] for s in ab_students])

    # 5. One-line map() formatting sorted by name
    formatted = list(
        map(
            lambda s: f"{s['name']}: {s['score']} ({s['grade']})",
            sorted(STUDENTS, key=lambda s: str(s['name'])),
        )
    )
    print('5. Formatted by name ->', formatted)

    # Stretch: three calls with three key lambdas via one helper
    print(
        'Stretch score / name / city ->',
        [s['name'] for s in leaderboard(STUDENTS, key_func=lambda s: int(s['score']), reverse=True)],
        [s['name'] for s in leaderboard(STUDENTS, key_func=lambda s: str(s['name']))],
        [s['name'] for s in leaderboard(STUDENTS, key_func=lambda s: str(s['city']))],
    )


if __name__ == '__main__':
    main()

# Reflection:
# `STUDENTS.sort(...)` mutates the `STUDENTS` list in place and returns `None`, destroying
# the original order, whereas `sorted(STUDENTS, ...)` builds and returns a new sorted list.
# Whenever you still need the original order afterward (for example for another report or
# comparison), `sorted()` is the right choice.
