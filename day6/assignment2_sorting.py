"""Day 6 Assignment 2: Sorting Lists with Key Functions and Tiebreakers."""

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
    """Run all five sorting exercises on copies of the trainee dataset."""
    # 1. In-place score descending using .sort()
    by_score_in_place = [dict(t) for t in TRAINEES]
    by_score_in_place.sort(key=lambda t: int(t['score']), reverse=True)
    print('1. In-place score desc ->', by_score_in_place)

    # 2. Alphabetical by name using sorted() — confirm original unchanged
    by_name = sorted(TRAINEES, key=lambda t: str(t['name']))
    print('2. Sorted by name ->', [t['name'] for t in by_name])
    print('   Original first item still ->', TRAINEES[0]['name'])

    # 3. Score descending, then name ascending tiebreaker
    by_score_tiebreak = sorted(
        TRAINEES, key=lambda t: (-int(t['score']), str(t['name']))
    )
    print('3. Score desc + name asc ->', [(t['name'], t['score']) for t in by_score_tiebreak])

    # 4. City ascending, then score descending within each city
    by_city_score = sorted(TRAINEES, key=lambda t: (str(t['city']), -int(t['score'])))
    print(
        '4. City asc + score desc ->',
        [(t['city'], t['name'], t['score']) for t in by_city_score],
    )

    # 5. Leaderboard strings
    leaderboard = [
        f"Rank {rank}: {t['name']} -- {t['score']} ({t['city']})"
        for rank, t in enumerate(by_score_tiebreak, start=1)
    ]
    print('5. Leaderboard:')
    for line in leaderboard:
        print('  ', line)


def cmp_passing_first(a: dict[str, Any], b: dict[str, Any]) -> int:
    """Stretch comparator: passing (>= 60) first, then score descending."""
    a_pass = int(a['score']) >= 60
    b_pass = int(b['score']) >= 60
    if a_pass != b_pass:
        return -1 if a_pass else 1
    if int(a['score']) != int(b['score']):
        return int(b['score']) - int(a['score'])
    return -1 if str(a['name']) < str(b['name']) else (1 if str(a['name']) > str(b['name']) else 0)


def main() -> None:
    """Run all Day 6 Assignment 2 checks."""
    demonstrate_sorts()
    stretch_sorted = sorted(TRAINEES, key=cmp_to_key(cmp_passing_first))
    print(
        '\nStretch cmp_to_key (passing first, score desc) ->',
        [(t['name'], t['score']) for t in stretch_sorted],
    )


if __name__ == '__main__':
    main()

# Reflection:
# 1. Choose `list.sort()` when sorting a large in-memory list that you own and no longer need in
#    its original order (saves allocating a duplicate list).
# 2. Choose `sorted()` when returning a view for one caller without mutating shared input data,
#    or when sorting a non-list iterable (dict items, set, or generator).
