from functools import partial, reduce

RAW = [' alice :92', 'BOB:55', 'charlie:78 ', 'diana:92', 'eve:45']


def parse(raw: str) -> tuple[str, int]:
    """Clean one 'name:score' string into (Title Name, int score)."""
    name, score = raw.split(':')
    return name.strip().title(), int(score)


def is_passing(record: tuple[str, int]) -> bool:
    """Return True when the trainee score is at least 60."""
    return record[1] >= 60


def pipeline(rows: list[str]) -> list[tuple[str, int]]:
    """Transform raw rows into passing (name, score) records using map and filter."""
    parsed = map(parse, rows)
    return list(filter(is_passing, parsed))


def pipeline_comp(rows: list[str]) -> list[tuple[str, int]]:
    """Same pipeline as a single list comprehension."""
    return [record for row in rows if is_passing(record := parse(row))]


# Clarity note: I find the list comprehension slightly easier to read for inline
# logic because it combines transforming and filtering in one left-to-right pass,
# while map/filter shines when reusing existing named functions cleanly.


def leaderboard(records: list[tuple[str, int]]) -> list[tuple[str, int]]:
    """Sort records by score descending, with name ascending as tiebreak."""
    return sorted(records, key=lambda r: (-r[1], r[0]))


def top_and_bottom(records: list[tuple[str, int]]) -> tuple[str, str]:
    """Return the names of the highest and lowest scorers."""
    highest = max(records, key=lambda r: r[1])[0]
    lowest = min(records, key=lambda r: r[1])[0]
    return highest, lowest


def curve(score: int, bonus: int, cap: int) -> int:
    """Add bonus points to score without exceeding cap."""
    return min(score + bonus, cap)


def main() -> None:
    print("parse(' alice :92') ->", parse(' alice :92'))

    passing = pipeline(RAW)
    print('pipeline(RAW) ->', passing)
    assert passing == pipeline_comp(RAW)

    ranked = leaderboard(passing)
    print('leaderboard ->', ranked)
    print('top_and_bottom ->', top_and_bottom(passing))

    # Fold all scores with reduce (explicit initial=0) and verify against sum()
    total_reduce = reduce(lambda acc, r: acc + r[1], passing, 0)
    total_sum = sum(score for _, score in passing)
    assert total_reduce == total_sum
    print('total score ->', total_reduce)

    # Stretch: partial pre-fills bonus=5 and cap=100, leaving only score
    curve5 = partial(curve, bonus=5, cap=100)
    curved_scores = list(map(curve5, [score for _, score in passing]))
    print('curved scores (+5, cap 100) ->', curved_scores)


if __name__ == '__main__':
    main()

# Reflection:
# 1. Prefer map(parse, RAW) when an existing named function already matches each
#    item (no lambda boilerplate needed, e.g. map(str.strip, names) or map(parse, RAW)).
# 2. Prefer [parse(r) for r in RAW] when combining transformation with filtering
#    or inline expressions, because a comprehension avoids nesting map/filter calls.
