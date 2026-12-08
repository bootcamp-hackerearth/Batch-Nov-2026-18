"""Day 4 Assignment 4: Booleans, Falsy Checks, Short-Circuiting, and None."""

from typing import Any


def is_empty_input(value: str | None) -> bool:
    """Return True for None, empty string, or whitespace-only strings using falsy checks.

    Args:
        value: Optional string input.

    Returns:
        True when input carries no visible text, else False.
    """
    return not (value and value.strip())


def get_display_name(name: str | None, default: str = 'Anonymous') -> str:
    """Return stripped name when non-empty, otherwise fall back to default via short-circuit.

    Args:
        name: Optional display name.
        default: Fallback string when name is empty/None.

    Returns:
        Resolved non-empty display name.
    """
    return (name and name.strip()) or default


def count_passing(scores: list[int], threshold: int = 60) -> int:
    """Count scores meeting threshold using bool arithmetic inside sum().

    Args:
        scores: List of integer scores.
        threshold: Minimum passing score (default 60).

    Returns:
        Number of passing scores.
    """
    return sum(score >= threshold for score in scores)


def find_trainee(name: str, trainees: list[dict[str, Any]]) -> dict[str, Any] | None:
    """Search trainee dicts case-insensitively by name.

    Args:
        name: Name to locate.
        trainees: List of trainee dicts containing 'name' keys.

    Returns:
        Matching trainee dict, or None if not found.
    """
    target = name.strip().lower()
    for trainee in trainees:
        if str(trainee.get('name', '')).lower() == target:
            return trainee
    return None


def describe_trainee(name: str, trainees: list[dict[str, Any]]) -> str:
    """Return a formatted status summary for a trainee, checking absence with `is None`.

    Args:
        name: Trainee name to look up.
        trainees: List of trainee records.

    Returns:
        Formatted PASS/FAIL summary or 'not found' message.
    """
    record = find_trainee(name, trainees)
    if record is None:
        return f'{name} not found in the batch'
    verdict = 'PASS' if int(record['score']) >= 60 else 'FAIL'
    return f"{record['name']}: {record['score']} ({verdict})"


def safe_divide(a: float, b: float) -> float | None:
    """Stretch: divide a by b, returning None instead of raising ZeroDivisionError.

    Args:
        a: Dividend.
        b: Divisor.

    Returns:
        Quotient a / b, or None if b == 0.
    """
    if b == 0:
        return None
    return a / b


def main() -> None:
    """Run all Day 4 Assignment 4 checks."""
    print('is_empty_input ->', is_empty_input(None), is_empty_input(''), is_empty_input('  '), is_empty_input('Alice'))
    print('get_display_name ->', get_display_name(None), get_display_name(''), get_display_name('Bob'))
    print('count_passing ->', count_passing([85, 42, 91, 67, 78, 55, 96]))

    trainees: list[dict[str, Any]] = [
        {'name': 'Alice', 'score': 92},
        {'name': 'Bob', 'score': 55},
    ]
    print("find_trainee('alice') ->", find_trainee('alice', trainees))
    print("find_trainee('charlie') ->", find_trainee('charlie', trainees))
    print("describe_trainee('alice') ->", describe_trainee('alice', trainees))
    print("describe_trainee('charlie') ->", describe_trainee('charlie', trainees))

    res = safe_divide(10, 0)
    if res is None:
        print('safe_divide(10, 0) returned None sentinel (cannot divide by zero)')
    else:
        print('safe_divide result ->', res)


if __name__ == '__main__':
    main()

# Reflection:
# Python uses `is None` because `None` is a single unique object in memory, so `is` performs a
# fast identity comparison that cannot be tricked. Custom classes can override `__eq__` (for
# example returning `True` for anything or raising an error on unexpected comparisons), causing
# `obj == None` to lie or fail unexpectedly.
