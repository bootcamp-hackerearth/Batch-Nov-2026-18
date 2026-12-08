"""Day 4 Assignment 4: Booleans, Falsy Values & None Sentinel."""

from typing import Any


def is_empty_input(value: str | None) -> bool:
    """Return True for None, empty, or whitespace-only input via falsy checks."""
    return not (value and value.strip())


def get_display_name(name: str | None, default: str = 'Anonymous') -> str:
    """Return stripped name if non-empty, else default using short-circuit `or`."""
    return (name and name.strip()) or default


def count_passing(scores: list[int], threshold: int = 60) -> int:
    """Count scores >= threshold using sum() and bool arithmetic."""
    return sum(score >= threshold for score in scores)


def find_trainee(name: str, trainees: list[dict[str, Any]]) -> dict[str, Any] | None:
    """Find a trainee dict case-insensitively by name, returning None if absent."""
    target = name.strip().lower()
    for t in trainees:
        if str(t.get('name', '')).lower() == target:
            return t
    return None


def describe_trainee(name: str, trainees: list[dict[str, Any]]) -> str:
    """Return formatted PASS/FAIL summary or 'not found' using `is None`."""
    record = find_trainee(name, trainees)
    if record is None:
        return f'{name} not found in the batch'
    verdict = 'PASS' if int(record['score']) >= 60 else 'FAIL'
    return f"{record['name']}: {record['score']} ({verdict})"


def safe_divide(a: float, b: float) -> float | None:
    """Stretch: divide a by b, returning None when b == 0."""
    return None if b == 0 else a / b


if __name__ == '__main__':
    print(is_empty_input(None), is_empty_input(' '), is_empty_input('Alice'))
    print(get_display_name(None), '|', get_display_name('Bob'))
    print('Passing:', count_passing([85, 42, 91, 67, 78, 55, 96]))

    batch: list[dict[str, Any]] = [{'name': 'Alice', 'score': 92}, {'name': 'Bob', 'score': 55}]
    print(describe_trainee('alice', batch), '|', describe_trainee('charlie', batch))

    res = safe_divide(10, 0)
    print('Cannot divide by zero' if res is None else f'Result: {res}')

# Reflection: Python uses `is None` because `None` is a unique singleton and `is` checks memory
# identity directly. Custom classes can override `__eq__`, making `obj == None` unreliable.
