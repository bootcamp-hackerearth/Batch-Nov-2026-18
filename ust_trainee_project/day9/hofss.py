from functools import partial, reduce

RAW: list[str] = [" alice:92", "BOB:55", "charlie:78", "diana: 92", "eve:45"]


def parse(raw: str) -> tuple[str, int]:
    """Parse 'name:score' into a cleaned (title-cased name, int score) tuple.

    Args:
        raw: Raw colon-delimited string containing name and integer score.

    Returns:
        Tuple of (cleaned_name, score).
    """
    name, score_str = raw.split(":")
    return name.strip().title(), int(score_str.strip())


def is_passing(record: tuple[str, int]) -> bool:
    """Return True when the trainee score is at least 60.

    Args:
        record: Tuple of (name, score).

    Returns:
        Boolean indicating passing status.
    """
    return record[1] >= 60


def pipeline(rows: list[str]) -> list[tuple[str, int]]:
    """Transform raw rows into passing (name, score) tuples via map and filter.

    Args:
        rows: List of raw 'name:score' strings.

    Returns:
        Filtered list of passing (name, score) tuples.
    """
    parsed = map(parse, rows)
    return list(filter(is_passing, parsed))


def pipeline_comprehension(rows: list[str]) -> list[tuple[str, int]]:
    """Equivalent single list comprehension for the parse-and-filter pipeline.

    Args:
        rows: List of raw 'name:score' strings.

    Returns:
        Filtered list of passing (name, score) tuples.
    """
    # Comment: The single list comprehension is clearer when combining filtering
    # and transformation inline without intermediate iterator wrappers, whereas
    # map()/filter() reads cleanly when chaining existing named functions.
    return [
        parsed
        for row in rows
        if is_passing(parsed := parse(row))
    ]


def leaderboard(records: list[tuple[str, int]]) -> list[tuple[str, int]]:
    """Sort records by score descending, then name ascending as tiebreak.

    Args:
        records: List of (name, score) tuples.

    Returns:
        Sorted list of (name, score) tuples.
    """
    return sorted(records, key=lambda t: (-t[1], t[0]))


def top_and_bottom(records: list[tuple[str, int]]) -> tuple[str, str]:
    """Return names of highest and lowest scorers using max() and min().

    Args:
        records: Non-empty list of (name, score) tuples.

    Returns:
        Tuple of (highest_scorer_name, lowest_scorer_name).

    Raises:
        ValueError: If records is empty.
    """
    if not records:
        raise ValueError("records must not be empty")
    highest = max(records, key=lambda t: t[1])[0]
    lowest = min(records, key=lambda t: t[1])[0]
    return highest, lowest


def total_score_reduce(records: list[tuple[str, int]]) -> int:
    """Fold all scores into a single total using functools.reduce and verify with sum().

    Args:
        records: List of (name, score) tuples.

    Returns:
        Sum of all scores.
    """
    reduced = reduce(lambda acc, rec: acc + rec[1], records, 0)
    built_in_sum = sum(score for _, score in records)
    assert reduced == built_in_sum
    return reduced


# Stretch: partial() pre-filling bonus=5 and cap=100
def curve(score: int, bonus: int, cap: int) -> int:
    """Add bonus to score capped at cap."""
    return min(score + bonus, cap)


curve5 = partial(curve, bonus=5, cap=100)


def apply_curve_map(scores: list[int]) -> list[int]:
    """Apply curve5 across scores in a single map() call."""
    return list(map(curve5, scores))


# Reflection: Prefer map(parse, RAW) when an existing named function already
# performs the exact transformation without needing a lambda wrapper; prefer
# [parse(r) for r in RAW] when combining inline expressions with filtering or
# prioritizing standard Pythonic readability.


if __name__ == "__main__":
    passed = pipeline(RAW)
    print("pipeline:", passed)
    print("leaderboard:", leaderboard(passed))
    print("top_and_bottom:", top_and_bottom(passed))
    print("total:", total_score_reduce(passed))
    print("curved:", apply_curve_map([72, 88, 97]))