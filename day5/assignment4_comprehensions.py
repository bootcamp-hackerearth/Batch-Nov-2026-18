"""Day 5 Assignment 4: List, Dict, Set Comprehensions & Generators."""

from typing import Any

TRAINEES: list[dict[str, Any]] = [
    {'name': ' priya ', 'score': 88, 'enrolled': True, 'city': 'Chennai'},
    {'name': 'RAHUL', 'score': 54, 'enrolled': True, 'city': 'Bangalore'},
    {'name': ' Sneha', 'score': 91, 'enrolled': False, 'city': 'Chennai'},
    {'name': 'arjun', 'score': 73, 'enrolled': True, 'city': 'Mumbai'},
    {'name': ' MEERA ', 'score': 47, 'enrolled': True, 'city': 'Chennai'},
]


def transform_trainees(trainees: list[dict[str, Any]]) -> dict[str, Any]:
    """Produce Task 1 comprehension outputs (equivalent loops shown in comments)."""
    # Loop: for t in trainees -> cleaned.append(t['name'].strip().title())
    names = [str(t['name']).strip().title() for t in trainees]
    # Loop: if t['enrolled'] -> scores.append(t['score'])
    scores = [int(t['score']) for t in trainees if t['enrolled']]
    # Loop: if enrolled and score >= 60 -> passing[name] = score
    passing = {str(t['name']).strip().title(): int(t['score']) for t in trainees if t['enrolled'] and int(t['score']) >= 60}
    # Loop: if enrolled -> cities.add(t['city'])
    cities = {str(t['city']) for t in trainees if t['enrolled']}
    # Loop: if enrolled -> outcomes.append((name, 'PASS'/'FAIL'))
    outcomes = [(str(t['name']).strip().title(), 'PASS' if int(t['score']) >= 60 else 'FAIL') for t in trainees if t['enrolled']]
    return {'names': names, 'scores': scores, 'passing': passing, 'cities': cities, 'outcomes': outcomes}


def aggregate_enrolled(trainees: list[dict[str, Any]]) -> dict[str, Any]:
    """Compute Task 2 single-expression generator aggregations (no intermediate lists)."""
    # Loop equivalents: accumulate sums/counts or check conditions across enrolled trainees
    total = sum(int(t['score']) for t in trainees if t['enrolled'])
    passed = sum(1 for t in trainees if t['enrolled'] and int(t['score']) >= 60)
    count = sum(1 for t in trainees if t['enrolled'])
    return {
        'total': total,
        'passed': passed,
        'avg': round(total / count, 2) if count else 0.0,
        'all_len_gt3': all(len(str(t['name']).strip()) > 3 for t in trainees if t['enrolled']),
        'any_90_plus': any(int(t['score']) >= 90 for t in trainees if t['enrolled']),
    }


def judgment_calls() -> None:
    """Task 3 + Stretch: compare comprehensions vs nested loops."""
    sentence = 'the quick brown fox jumps over the lazy dog'
    # Simple one-line filter+upper fits a list comprehension cleanly.
    long_words = [w.upper() for w in sentence.split() if len(w) > 4]
    # Clean 1-to-1 key/value mapping fits a dict comprehension.
    actions = {str(t['name']).strip().title(): ('certificate' if int(t['score']) >= 60 else 'remediation') for t in TRAINEES if t['enrolled']}

    data: list[dict[str, Any]] = [{'name': 'Alice', 'modules': ['Git', 'Python']}, {'name': 'Bob', 'modules': ['Git', 'Agile']}]
    # Two-level flatten works cleanly in one short comprehension:
    pairs = [(str(d['name']), str(m)) for d in data for m in d['modules']]

    # Stretch: nested for-loop rewrite (often easier for new readers because nesting order is explicit)
    pairs_loop: list[tuple[str, str]] = []
    for d in data:
        for m in d['modules']:
            pairs_loop.append((str(d['name']), str(m)))
    assert pairs == pairs_loop
    print('Task 3 ->', long_words, '|', actions, '|', pairs)


if __name__ == '__main__':
    print('Task 1 ->', transform_trainees(TRAINEES))
    print('Task 2 ->', aggregate_enrolled(TRAINEES))
    judgment_calls()

# Reflection: Prefer a list comprehension when you need to iterate multiple times, index, or
# check len(); prefer a generator expression for single-pass reductions like sum(), any(), or all().
