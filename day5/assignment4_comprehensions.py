"""Day 5 Assignment 4: List, Dict, Set Comprehensions & Generator Expressions."""

from typing import Any

TRAINEES: list[dict[str, Any]] = [
    {'name': ' priya ', 'score': 88, 'enrolled': True, 'city': 'Chennai'},
    {'name': 'RAHUL', 'score': 54, 'enrolled': True, 'city': 'Bangalore'},
    {'name': ' Sneha', 'score': 91, 'enrolled': False, 'city': 'Chennai'},
    {'name': 'arjun', 'score': 73, 'enrolled': True, 'city': 'Mumbai'},
    {'name': ' MEERA ', 'score': 47, 'enrolled': True, 'city': 'Chennai'},
]


def transform_trainees(trainees: list[dict[str, Any]]) -> dict[str, Any]:
    """Produce all five comprehension outputs from the trainee dataset."""
    # Loop version 1:
    # cleaned_names = []
    # for t in trainees:
    #     cleaned_names.append(str(t['name']).strip().title())
    cleaned_names = [str(t['name']).strip().title() for t in trainees]

    # Loop version 2:
    # enrolled_scores = []
    # for t in trainees:
    #     if t['enrolled']:
    #         enrolled_scores.append(int(t['score']))
    enrolled_scores = [int(t['score']) for t in trainees if t['enrolled']]

    # Loop version 3:
    # passing_map = {}
    # for t in trainees:
    #     if t['enrolled'] and int(t['score']) >= 60:
    #         passing_map[str(t['name']).strip().title()] = int(t['score'])
    passing_map = {
        str(t['name']).strip().title(): int(t['score'])
        for t in trainees
        if t['enrolled'] and int(t['score']) >= 60
    }

    # Loop version 4:
    # enrolled_cities = set()
    # for t in trainees:
    #     if t['enrolled']:
    #         enrolled_cities.add(str(t['city']))
    enrolled_cities = {str(t['city']) for t in trainees if t['enrolled']}

    # Loop version 5:
    # outcomes = []
    # for t in trainees:
    #     if t['enrolled']:
    #         status = 'PASS' if int(t['score']) >= 60 else 'FAIL'
    #         outcomes.append((str(t['name']).strip().title(), status))
    outcomes = [
        (str(t['name']).strip().title(), 'PASS' if int(t['score']) >= 60 else 'FAIL')
        for t in trainees
        if t['enrolled']
    ]

    return {
        'cleaned_names': cleaned_names,
        'enrolled_scores': enrolled_scores,
        'passing_map': passing_map,
        'enrolled_cities': enrolled_cities,
        'outcomes': outcomes,
    }


def aggregate_enrolled(trainees: list[dict[str, Any]]) -> dict[str, Any]:
    """Compute five single-expression generator aggregations with no intermediate lists."""
    # Loop version: sum scores of enrolled trainees
    total_score = sum(int(t['score']) for t in trainees if t['enrolled'])

    # Loop version: count passing enrolled trainees
    passing_count = sum(1 for t in trainees if t['enrolled'] and int(t['score']) >= 60)

    # Loop version: count enrolled then divide sum for average (0.0 if none)
    enrolled_count = sum(1 for t in trainees if t['enrolled'])
    average_score = total_score / enrolled_count if enrolled_count else 0.0

    # Loop version: check all enrolled cleaned names > 3 characters
    all_long_names = all(len(str(t['name']).strip()) > 3 for t in trainees if t['enrolled'])

    # Loop version: check if any enrolled scored >= 90
    any_90_plus = any(int(t['score']) >= 90 for t in trainees if t['enrolled'])

    return {
        'total_score': total_score,
        'passing_count': passing_count,
        'average_score': round(average_score, 2),
        'all_long_names': all_long_names,
        'any_90_plus': any_90_plus,
    }


def judgment_calls() -> None:
    """Task 3 + Stretch: compare comprehensions vs nested loops."""
    sentence = 'the quick brown fox jumps over the lazy dog'
    # Justification 1: Simple filter + transform on one line fits a list comprehension cleanly.
    long_words = [w.upper() for w in sentence.split() if len(w) > 4]

    # Justification 2: Direct key/value mapping for a condition fits a dict comprehension cleanly.
    action_map = {
        str(t['name']).strip().title(): (
            'certificate' if int(t['score']) >= 60 else 'remediation'
        )
        for t in TRAINEES
        if t['enrolled']
    }

    data: list[dict[str, Any]] = [
        {'name': 'Alice', 'modules': ['Git', 'Python']},
        {'name': 'Bob', 'modules': ['Git', 'Agile']},
    ]
    # Justification 3: Two-level flattening works in one short nested comprehension.
    pairs_comp = [(str(d['name']), str(m)) for d in data for m in d['modules']]

    # Stretch: nested for-loop equivalent for comparison
    pairs_loop: list[tuple[str, str]] = []
    for entry in data:
        for mod in entry['modules']:
            pairs_loop.append((str(entry['name']), str(mod)))

    assert pairs_comp == pairs_loop
    # Comparison: For two nested loops, a new reader often grasps the indented `for` loop
    # faster because the outer-then-inner order reads top-to-bottom explicitly.

    print('long_words ->', long_words)
    print('action_map ->', action_map)
    print('pairs ->', pairs_comp)


def main() -> None:
    """Run all Day 5 Assignment 4 checks."""
    print('Task 1 ->', transform_trainees(TRAINEES))
    print('Task 2 ->', aggregate_enrolled(TRAINEES))
    judgment_calls()


if __name__ == '__main__':
    main()

# Reflection:
# Prefer a list comprehension `[x * 2 for x in items]` when you need to reuse the resulting
# collection multiple times, check `len()`, or slice/index it.
# Prefer a generator expression `sum(x * 2 for x in items)` when streaming a huge sequence into
# a single-pass consumer like `sum()`, `any()`, or `all()` without allocating a full list.
