from functools import reduce
from typing import Any

TRAINEES: dict[str, dict[str, Any]] = {
    "T001": {
        "name": "Priya",
        "dept": "Python",
        "scores": {"week1": 88, "week2": 92, "week3": 78},
    },
    "T002": {
        "name": "Rohan",
        "dept": "Python",
        "scores": {"week1": 55, "week2": 62, "week3": 70},
    },
    "T003": {
        "name": "Sneha",
        "dept": ".NET",
        "scores": {"week1": 90, "week2": 87, "week3": 95},
    },
    "T004": {
        "name": "Aditya",
        "dept": ".NET",
        "scores": {"week1": 45, "week2": 50, "week3": 58},
    },
}


def get_average(trainee_id: str) -> float:
    """Return average score across all recorded weeks for a trainee."""
    record = TRAINEES.get(trainee_id)
    if record is None:
        raise ValueError(f"Trainee not found: {trainee_id}")
    scores = record.get("scores", {})
    if not scores:
        return 0.0
    return round(sum(scores.values()) / len(scores), 1)


def top_week(trainee_id: str) -> tuple[str, int]:
    """Return (week_name, score) for the trainee's highest-scoring week."""
    record = TRAINEES.get(trainee_id)
    if record is None:
        raise ValueError(f"Trainee not found: {trainee_id}")
    scores = record.get("scores", {})
    if not scores:
        raise ValueError(f"No scores recorded for {trainee_id}")
    return max(scores.items(), key=lambda item: item[1])


def add_score(trainee_id: str, week: str, score: int) -> None:
    """Add or update a weekly score for an existing trainee."""
    record = TRAINEES.get(trainee_id)
    if record is None:
        raise ValueError(f"Trainee not found: {trainee_id}")
    scores = record.setdefault("scores", {})
    scores[week] = score


def safe_nested_get(data: dict[str, Any], *keys: str, default: Any = None) -> Any:
    """Safely traverse nested dicts using *keys and return default if missing."""
    current: Any = data
    for key in keys:
        if not isinstance(current, dict) or key not in current:
            return default
        current = current[key]
    return current


def averages_dict() -> dict[str, float]:
    """Map each trainee ID to their average score via dict comprehension."""
    return {tid: get_average(tid) for tid in TRAINEES}


def dept_filter(dept: str) -> dict[str, str]:
    """Return {trainee_id: name} for trainees belonging to dept."""
    return {
        tid: record.get("name", "")
        for tid, record in TRAINEES.items()
        if record.get("dept") == dept
    }


def score_lookup() -> dict[str, dict[str, int]]:
    """Return {trainee_name: scores_dict} using dict comprehension."""
    return {
        record.get("name", tid): dict(record.get("scores", {}))
        for tid, record in TRAINEES.items()
    }


def top_performers(threshold: float = 75.0) -> dict[str, float]:
    """Return {trainee_id: average} for trainees with average > threshold."""
    return {
        tid: avg
        for tid, avg in averages_dict().items()
        if avg > threshold
    }


# Stretch: merge_and_override left-to-right without mutating inputs
def merge_and_override(
    base: dict[str, Any], *overrides: dict[str, Any]
) -> dict[str, Any]:
    """Merge base dict and override dicts left-to-right into a new dict."""
    return reduce(lambda acc, item: acc | item, overrides, dict(base))


# Reflection: A dict comprehension is preferred when building or filtering a
# dictionary from an iterable in a single clear expression with minimal boilerplate.
# A for loop is more appropriate when constructing entries requires multi-step
# validation, error handling, conditional side effects, or complex nested logic.


if __name__ == "__main__":
    print("averages_dict:", averages_dict())
    print("dept_filter('.NET'):", dept_filter(".NET"))
    print("top_performers(75.0):", top_performers(75.0))
    print("safe_nested_get:", safe_nested_get(TRAINEES, "T001", "scores", "week1"))
    print("safe_nested_get missing:", safe_nested_get(TRAINEES, "T001", "scores", "week99", default=0))