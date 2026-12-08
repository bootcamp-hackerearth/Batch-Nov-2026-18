"""Day 8 Assignment 3: Lambda Expressions as Key & Filter Functions."""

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
    students: list[dict[str, Any]], *, key_func: Callable[[dict[str, Any]], Any], reverse: bool = False
) -> list[dict[str, Any]]:
    """Stretch: reusable sorted() wrapper accepting any key lambda."""
    return sorted(students, key=key_func, reverse=reverse)


if __name__ == '__main__':
    print('1. Score desc:', [(s['name'], s['score']) for s in sorted(STUDENTS, key=lambda s: int(s['score']), reverse=True)])
    print('2. City+Score:', [(s['city'], s['name'], s['score']) for s in sorted(STUDENTS, key=lambda s: (str(s['city']), -int(s['score'])))])
    print('3. Top/Bottom:', max(STUDENTS, key=lambda s: int(s['score']))['name'], '/', min(STUDENTS, key=lambda s: int(s['score']))['name'])
    print('4. A/B grades:', [s['name'] for s in filter(lambda s: s['grade'] in {'A', 'B'}, STUDENTS)])
    print('5. Map+sorted:', list(map(lambda s: f"{s['name']}: {s['score']} ({s['grade']})", sorted(STUDENTS, key=lambda s: str(s['name'])))))
    print(
        'Stretch ->',
        [s['name'] for s in leaderboard(STUDENTS, key_func=lambda s: int(s['score']), reverse=True)],
        [s['name'] for s in leaderboard(STUDENTS, key_func=lambda s: str(s['name']))],
        [s['name'] for s in leaderboard(STUDENTS, key_func=lambda s: str(s['city']))],
    )

# Reflection: `STUDENTS.sort()` mutates the original list in place and returns None, whereas
# `sorted(STUDENTS)` returns a new list so the original order stays intact for later use.
