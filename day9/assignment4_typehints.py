from typing import Any

RAW = [' alice :92', 'BOB:55', 'charlie:78 ', 'diana:92', 'eve:45']


def average(scores: list[int]) -> float:
    """Return the arithmetic mean of integer scores."""
    return sum(scores) / len(scores)  # -> float because '/' always produces a float


def tally(grades: list[str]) -> dict[str, int]:
    """Count occurrences of each letter grade."""
    counts: dict[str, int] = {}
    for grade in grades:
        counts[grade] = counts.get(grade, 0) + 1
    return counts  # -> dict[str, int] mapping grade string to integer count


def parse(raw: str) -> tuple[str, int]:
    """Parse 'name:score' into a (Name, int) pair."""
    name, score = raw.split(':')
    return name.strip().title(), int(score)  # -> tuple[str, int] for fixed 2-item (str, int) pair


def unique_cities(trainees: list[dict[str, Any]]) -> set[str]:
    """Return the set of distinct cities from trainee dictionaries."""
    return {str(t['city']) for t in trainees}  # -> set[str] deduplicates city names


def log(message: str) -> None:
    """Print a log line and return nothing."""
    print(f'[LOG] {message}')  # -> None because the function performs output only


def from_rows(rows: list[str]) -> list[tuple[str, int]]:
    """Parse a list of 'name:score' strings into (name, score) tuples."""
    return [parse(row) for row in rows]


def summarise(records: list[tuple[str, int]]) -> dict[str, float]:
    """Compute count, mean, and best score as floats."""
    scores = [score for _, score in records]
    return {
        'count': float(len(scores)),
        'mean': sum(scores) / len(scores),
        'best': float(max(scores)),
    }


def main() -> None:
    sample_trainees: list[dict[str, Any]] = [
        {'name': 'Alice', 'city': 'Kochi'},
        {'name': 'Bob', 'city': 'Chennai'},
        {'name': 'Diana', 'city': 'Kochi'},
    ]
    log(f"average: {average([92, 55, 78])}")
    log(f"tally: {tally(['A', 'B', 'A'])}")
    log(f"cities: {sorted(unique_cities(sample_trainees))}")

    records = from_rows(RAW)
    print('summarise(from_rows(RAW)) ->', summarise(records))

    # Deliberate wrong-type call test:
    # Editor / mypy BEFORE running: flags Argument 1 to "summarise" has incompatible type "str";
    # expected "list[tuple[str, int]]" [arg-type].
    # Python AT RUNTIME: ignores hints and crashes inside summarise() with ValueError when
    # unpacking `for _, score in records` on the 1-character string 'o'.
    # Stretch mypy error pasted from `mypy assignment4_typehints.py`:
    # assignment4_typehints.py:71: error: Argument 1 to "summarise" has incompatible type "str"; expected "list[tuple[str, int]]"  [arg-type]
    try:
        summarise('oops')  # type: ignore[arg-type]
    except ValueError as exc:
        print('Runtime error on summarise("oops") ->', type(exc).__name__, exc)


if __name__ == '__main__':
    main()

# Reflection:
# 1. Parameter hints (`records: list[tuple[str, int]]`) catch passing the wrong shape
#    (such as a raw `str` instead of parsed tuples) in the editor or `mypy` before running.
# 2. Return hints (`-> dict[str, float]`, `-> None`) stop callers from treating `log()` as
#    returning a value or expecting integer/string types where floats are returned.
