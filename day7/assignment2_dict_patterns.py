"""Day 7 Assignment 2: Merging, Nested Dicts, and Dict Comprehensions."""

from functools import reduce
from typing import Any

TRAINEES: dict[str, dict[str, Any]] = {
    'T001': {'name': 'Priya', 'dept': 'Python', 'scores': {'week1': 88, 'week2': 92, 'week3': 78}},
    'T002': {'name': 'Rohan', 'dept': 'Python', 'scores': {'week1': 55, 'week2': 62, 'week3': 70}},
    'T003': {'name': 'Sneha', 'dept': '.NET', 'scores': {'week1': 90, 'week2': 87, 'week3': 95}},
    'T004': {'name': 'Aditya', 'dept': '.NET', 'scores': {'week1': 45, 'week2': 50, 'week3': 58}},
}


def get_average(trainee_id: str) -> float:
    """Return rounded average weekly score for trainee_id using .get()."""
    record = TRAINEES.get(trainee_id)
    if record is None:
        raise ValueError(f'unknown trainee_id: {trainee_id!r}')
    scores: dict[str, int] = record.get('scores', {})
    if not scores:
        return 0.0
    return round(sum(scores.values()) / len(scores), 1)


def top_week(trainee_id: str) -> tuple[str, int]:
    """Return (week_name, score) for trainee_id's highest scoring week."""
    record = TRAINEES.get(trainee_id)
    if record is None:
        raise ValueError(f'unknown trainee_id: {trainee_id!r}')
    scores: dict[str, int] = record.get('scores', {})
    return max(scores.items(), key=lambda item: item[1])


def add_score(trainee_id: str, week: str, score: int) -> None:
    """Add or update a week score for an existing trainee."""
    record = TRAINEES.get(trainee_id)
    if record is None:
        raise ValueError(f'unknown trainee_id: {trainee_id!r}')
    record.setdefault('scores', {})[week] = score


def safe_nested_get(data: dict[Any, Any], *keys: str, default: object = None) -> object:
    """Safely walk nested dicts via *keys, returning default if any key is missing."""
    current: Any = data
    for key in keys:
        if not isinstance(current, dict) or key not in current:
            return default
        current = current.get(key)
    return current


def averages_dict() -> dict[str, float]:
    """Map each trainee ID to their average score via a dict comprehension."""
    return {tid: get_average(tid) for tid in TRAINEES}


def dept_filter(dept: str) -> dict[str, str]:
    """Return {trainee_id: name} for trainees matching dept."""
    return {
        tid: str(rec.get('name', ''))
        for tid, rec in TRAINEES.items()
        if rec.get('dept') == dept
    }


def score_lookup() -> dict[str, dict[str, int]]:
    """Invert structure into {trainee_name: scores_dict}."""
    return {str(rec.get('name', '')): dict(rec.get('scores', {})) for rec in TRAINEES.values()}


def top_performers(threshold: float = 75.0) -> dict[str, float]:
    """Return {trainee_id: avg} for trainees whose average exceeds threshold."""
    return {
        tid: avg
        for tid in TRAINEES
        if (avg := get_average(tid)) > threshold
    }


def merge_and_override(base: dict[str, Any], *overrides: dict[str, Any]) -> dict[str, Any]:
    """Stretch: merge base with overrides left-to-right without mutating any input."""
    return reduce(lambda acc, nxt: acc | nxt, overrides, dict(base))


def main() -> None:
    """Run all Day 7 Assignment 2 checks."""
    print("averages_dict() ->", averages_dict())
    print("top_week('T001') ->", top_week('T001'))
    print("dept_filter('.NET') ->", dept_filter('.NET'))
    print("score_lookup() ->", score_lookup())
    print("top_performers(75.0) ->", top_performers(75.0))
    print(
        "safe_nested_get hit/miss ->",
        safe_nested_get(TRAINEES, 'T001', 'scores', 'week1'),
        safe_nested_get(TRAINEES, 'T001', 'scores', 'week99', default=0),
    )

    add_score('T002', 'week4', 82)
    print("After add_score('T002', 'week4', 82) avg ->", get_average('T002'))

    merged = merge_and_override({'a': 1, 'b': 2}, {'b': 20}, {'c': 3})
    print('merge_and_override ->', merged)


if __name__ == '__main__':
    main()

# Reflection:
# Dict comprehensions express simple 1-to-1 key/value transformations and filtering in a single
# readable expression with faster CPython bytecode construction. A `for` loop is better when
# building entries involves multiple statements, error handling, logging side effects, or
# complex accumulation logic.
