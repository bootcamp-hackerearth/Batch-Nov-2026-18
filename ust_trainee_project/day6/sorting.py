
from functools import cmp_to_key
from typing import Any


SAMPLE_TRAINEES: list[dict[str, Any]] = [
    {"name": "Charlie", "score": 78, "city": "Mumbai"},
    {"name": "Alice", "score": 92, "city": "Chennai"},
    {"name": "Bob", "score": 55, "city": "Chennai"},
    {"name": "Diana", "score": 92, "city": "Bangalore"},
    {"name": "Eve", "score": 67, "city": "Mumbai"},
]


def sort_by_score_desc(trainees: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Sort trainee dicts in place by score descending and return the list."""
    trainees.sort(key=lambda t: t["score"], reverse=True)
    return trainees


def sort_by_name_alpha(trainees: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Return a new list of trainee dicts sorted alphabetically by name."""
    return sorted(trainees, key=lambda t: t["name"])


def sort_by_score_then_name(
    trainees: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Return a new list sorted by score descending, then name ascending."""
    return sorted(trainees, key=lambda t: (-t["score"], t["name"]))


def sort_by_city_then_score(
    trainees: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Return a new list sorted by city ascending, then score descending."""
    return sorted(trainees, key=lambda t: (t["city"], -t["score"]))


def build_leaderboard(trainees: list[dict[str, Any]]) -> list[str]:
    """Build ranked leaderboard strings sorted by score descending, name ascending."""
    ranked = sort_by_score_then_name(trainees)
    return [
        f"Rank {rank}: {t['name']} - {t['score']} ({t['city']})"
        for rank, t in enumerate(ranked, start=1)
    ]


# Stretch: cmp_to_key custom comparator (passing >= 60 first, then score desc)
def sort_passing_first(
    trainees: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Sort passing trainees (score >= 60) first, then by score descending."""

    def compare(a: dict[str, Any], b: dict[str, Any]) -> int:
        a_pass = a["score"] >= 60
        b_pass = b["score"] >= 60
        if a_pass != b_pass:
            return -1 if a_pass else 1
        if a["score"] != b["score"]:
            return -1 if a["score"] > b["score"] else 1
        return 0

    return sorted(trainees, key=cmp_to_key(compare))


# Reflection: Use list.sort() when mutating a large list in place and the prior
# ordering is no longer needed (saving memory). Use sorted() when the original
# list order must remain intact or when sorting non-list iterables like tuples/sets.


if __name__ == "__main__":
    data_copy = [t.copy() for t in SAMPLE_TRAINEES]
    print("Score desc (in place):", sort_by_score_desc(data_copy))
    print("By name (sorted):", sort_by_name_alpha(SAMPLE_TRAINEES))
    print("Original unchanged:", SAMPLE_TRAINEES)
    print("By city then score:", sort_by_city_then_score(SAMPLE_TRAINEES))
    print("Leaderboard:", build_leaderboard(SAMPLE_TRAINEES))