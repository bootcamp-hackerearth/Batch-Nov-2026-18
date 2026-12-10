from collections.abc import Callable
from typing import Any

STUDENTS: list[dict[str, Any]] = [
    {"name": "Alice", "grade": "A", "score": 92, "city": "Chennai"},
    {"name": "Bob", "grade": "C", "score": 55, "city": "Mumbai"},
    {"name": "Charlie", "grade": "B", "score": 78, "city": "Chennai"},
    {"name": "Diana", "grade": "A", "score": 88, "city": "Bangalore"},
    {"name": "Eve", "grade": "D", "score": 42, "city": "Mumbai"},
    {"name": "Frank", "grade": "B", "score": 85, "city": "Chennai"},
]


def run_lambda_tasks(students: list[dict[str, Any]]) -> dict[str, Any]:
    """Execute sorting, extrema, filtering, and mapping tasks using lambdas."""
    # 1. Sort by score descending
    by_score_desc = sorted(students, key=lambda s: s["score"], reverse=True)
    for student in by_score_desc:
        print(f"{student['name']}: {student['score']}")

    # 2. Sort by city ascending, then score descending
    by_city_then_score = sorted(
        students, key=lambda s: (s["city"], -s["score"])
    )

    # 3. Highest and lowest scoring student
    highest = max(students, key=lambda s: s["score"])
    lowest = min(students, key=lambda s: s["score"])

    # 4. Filter to grades 'A' or 'B'
    top_grades = list(filter(lambda s: s["grade"] in {"A", "B"}, students))

    # 5. One-line map expression producing 'Name: Score (Grade)' sorted by name
    formatted_by_name = list(map(lambda s: f"{s['name']}: {s['score']} ({s['grade']})", sorted(students, key=lambda s: s["name"])))

    return {
        "by_score_desc": by_score_desc,
        "by_city_then_score": by_city_then_score,
        "highest": highest,
        "lowest": lowest,
        "top_grades": top_grades,
        "formatted_by_name": formatted_by_name,
    }


# Stretch: leaderboard helper accepting any key_func lambda
def leaderboard(
    students: list[dict[str, Any]],
    *,
    key_func: Callable[[dict[str, Any]], Any],
    reverse: bool = False,
) -> list[dict[str, Any]]:
    """Return students sorted according to the provided key_func."""
    return sorted(students, key=key_func, reverse=reverse)


# Reflection: STUDENTS.sort(key=...) mutates the list in place and returns None,
# overwriting the original ordering, whereas sorted(STUDENTS, key=...) returns
# a new sorted list while keeping STUDENTS untouched for later reuse.


if __name__ == "__main__":
    results = run_lambda_tasks(STUDENTS)
    print("Highest:", results["highest"])
    print("Lowest:", results["lowest"])
    print("Top grades:", [s["name"] for s in results["top_grades"]])
    print("Formatted:", results["formatted_by_name"])
    print("By score:", [s["name"] for s in leaderboard(STUDENTS, key_func=lambda s: s["score"], reverse=True)])
    print("By name:", [s["name"] for s in leaderboard(STUDENTS, key_func=lambda s: s["name"])])
    print("By city:", [s["name"] for s in leaderboard(STUDENTS, key_func=lambda s: s["city"])])