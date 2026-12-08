"""Day 7 Assignment 2: Merging, Nested Dicts & Dict Comprehensions."""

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
    rec = TRAINEES.get(trainee_id)
    if rec is None:
        raise ValueError(f'Unknown trainee: {trainee_id}')
    scores: dict[str, int] = rec.get('scores', {})
    return round(sum(scores.values()) / len(scores), 1) if scores else 0.0


def top_week(trainee_id: str) -> tuple[str, int]:
    """Return (week_name, score) with the highest score using max() on .items()."""
    rec = TRAINEES.get(trainee_id)
    if rec is None:
        raise ValueError(f'Unknown trainee: {trainee_id}')
    return max(dict(rec.get('scores', {})).items(), key=lambda kv: kv[1])


def add_score(trainee_id: str, week: str, score: int) -> None:
    """Add a week score to an existing trainee."""
    rec = TRAINEES.get(trainee_id)
    if rec is None:
        raise ValueError(f'Unknown trainee: {trainee_id}')
    rec.setdefault('scores', {})[week] = score


def safe_nested_get(data: dict[Any, Any], *keys: str, default: object = None) -> object:
    """Safely walk nested dicts by *keys, returning default if any step misses."""
    cur: Any = data
    for k in keys:
        if not isinstance(cur, dict) or k not in cur:
            return default
        cur = cur.get(k)
    return cur


def averages_dict() -> dict[str, float]:
    """Map trainee IDs to average scores."""
    return {tid: get_average(tid) for tid in TRAINEES}


def dept_filter(dept: str) -> dict[str, str]:
    """Return {id: name} for trainees in dept."""
    return {tid: str(r.get('name', '')) for tid, r in TRAINEES.items() if r.get('dept') == dept}


def score_lookup() -> dict[str, dict[str, int]]:
    """Return inverted {trainee_name: scores_dict}."""
    return {str(r.get('name', '')): dict(r.get('scores', {})) for _, r in TRAINEES.items()}


def top_performers(threshold: float = 75.0) -> dict[str, float]:
    """Return {id: avg} where average exceeds threshold."""
    return {tid: avg for tid in TRAINEES if (avg := get_average(tid)) > threshold}


def merge_and_override(base: dict[str, Any], *overrides: dict[str, Any]) -> dict[str, Any]:
    """Stretch: merge base and overrides left-to-right without mutating inputs."""
    return reduce(lambda a, b: a | b, overrides, dict(base))


if __name__ == '__main__':
    print('averages_dict:', averages_dict())
    print('top_week(T001):', top_week('T001'), '| .NET:', dept_filter('.NET'))
    print('score_lookup :', score_lookup())
    print('top_performers:', top_performers(75.0))
    print('nested hit/miss:', safe_nested_get(TRAINEES, 'T001', 'scores', 'week1'), safe_nested_get(TRAINEES, 'T001', 'scores', 'week99', default=0))
    add_score('T002', 'week4', 82)
    print('T002 new avg:', get_average('T002'), '| merge:', merge_and_override({'a': 1, 'b': 2}, {'b': 20}, {'c': 3}))

# Reflection: Prefer dict comprehensions for concise 1-to-1 transforms and filtering; use a for
# loop when entries require multi-step validation, logging, or complex error handling.
