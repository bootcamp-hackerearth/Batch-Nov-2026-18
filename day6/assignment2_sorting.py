"""Day 6 Assignment 2: Multi-Criteria Sorting & Key Functions."""

from functools import cmp_to_key
from typing import Any

TRAINEES: list[dict[str, Any]] = [
    {'name': 'Charlie', 'score': 78, 'city': 'Mumbai'},
    {'name': 'Alice', 'score': 92, 'city': 'Chennai'},
    {'name': 'Bob', 'score': 55, 'city': 'Chennai'},
    {'name': 'Diana', 'score': 92, 'city': 'Bangalore'},
    {'name': 'Eve', 'score': 67, 'city': 'Mumbai'},
]


def demonstrate_sorts() -> None:
    """Run all five sorting and leaderboard formatting steps."""
    in_place = [dict(t) for t in TRAINEES]
    in_place.sort(key=lambda t: int(t['score']), reverse=True)
    print('1. sort() desc ->', in_place)

    by_name = sorted(TRAINEES, key=lambda t: str(t['name']))
    print('2. sorted() name ->', [t['name'] for t in by_name], '| orig[0]:', TRAINEES[0]['name'])

    ranked = sorted(TRAINEES, key=lambda t: (-int(t['score']), str(t['name'])))
    print('3. Score desc + tiebreak ->', [(t['name'], t['score']) for t in ranked])

    by_city = sorted(TRAINEES, key=lambda t: (str(t['city']), -int(t['score'])))
    print('4. City asc + score desc ->', [(t['city'], t['name'], t['score']) for t in by_city])

    board = [f"Rank {i}: {t['name']} -- {t['score']} ({t['city']})" for i, t in enumerate(ranked, 1)]
    print('5. Leaderboard:\n  ' + '\n  '.join(board))


def cmp_passing_first(a: dict[str, Any], b: dict[str, Any]) -> int:
    """Stretch comparator: passing (>= 60) first, then score descending."""
    a_pass, b_pass = int(a['score']) >= 60, int(b['score']) >= 60
    if a_pass != b_pass:
        return -1 if a_pass else 1
    return int(b['score']) - int(a['score'])


if __name__ == '__main__':
    demonstrate_sorts()
    stretch = sorted(TRAINEES, key=cmp_to_key(cmp_passing_first))
    print('Stretch ->', [(t['name'], t['score']) for t in stretch])

# Reflection: Choose `list.sort()` when sorting a large list in place whose original order is
# not needed; choose `sorted()` to preserve the original list or sort non-list iterables.
