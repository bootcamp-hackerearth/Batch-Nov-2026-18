from typing import Any

RAW: list[str] = [" alice:92", "BOB:55", "charlie:78", "diana: 92", "eve:45"]


# Return hint float: dividing sum by count produces a floating-point average.
def average(scores: list[int]) -> float:
    """Return the arithmetic mean of integer scores."""
    return sum(scores) / len(scores)


# Return hint dict[str, int]: maps each grade string to its integer frequency.
def tally(grades: list[str]) -> dict[str, int]:
    """Count occurrences of each grade label."""
    counts: dict[str, int] = {}
    for g in grades:
        counts[g] = counts.get(g, 0) + 1
    return counts


# Return hint tuple[str, int]: returns a fixed 2-element (name, score) pair.
def parse(raw: str) -> tuple[str, int]:
    """Parse 'name:score' into a cleaned (name, score) tuple."""
    name, score = raw.split(":")
    return name.strip().title(), int(score.strip())


# Return hint set[str]: deduplicates trainee city names into a set of strings.
def unique_cities(trainees: list[dict[str, Any]]) -> set[str]:
    """Extract unique city names from trainee dictionaries."""
    return {str(t["city"]) for t in trainees if "city" in t}


# Return hint None: function only prints to stdout and returns no value.
def log(message: str) -> None:
    """Print a log message to standard output."""
    print(f"[LOG] {message}")


def from_rows(rows: list[str]) -> list[tuple[str, int]]:
    """Parse raw 'name:score' strings into (name, score) tuples."""
    return [parse(row) for row in rows]


def summarise(records: list[tuple[str, int]]) -> dict[str, float]:
    """Compute count, mean, and best score as floats from parsed records."""
    if not records:
        return {"count": 0.0, "mean": 0.0, "best": 0.0}
    scores = [score for _, score in records]
    return {
        "count": float(len(scores)),
        "mean": round(sum(scores) / len(scores), 1),
        "best": float(max(scores)),
    }


# Note on summarise('oops'):
# Before running: VS Code / Pylance underlines 'oops' with a type error
# ("Argument of type 'Literal['oops']' cannot be assigned to parameter 'records'
# of type 'list[tuple[str, int]]'").
# At runtime: Python ignores type hints, enters summarise(), and raises
# ValueError: not enough values to unpack (expected 2, got 1) on 'o'.
# Stretch mypy output:
# assignment4_typehints.py:67: error: Argument 1 to "summarise" has incompatible type "str"; expected "list[tuple[str, int]]"  [arg-type]


# Reflection: First, annotating summarise() with list[tuple[str, int]] flags
# passing raw unparsed strings (such as summarise('oops') or summarise(RAW))
# before running the script. Second, annotating parse() -> tuple[str, int]
# prevents downstream code from treating the score as a str during arithmetic.


if __name__ == "__main__":
    parsed_rows = from_rows(RAW)
    print("summarise(from_rows(RAW)):", summarise(parsed_rows))