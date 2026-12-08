"""Day 9 Assignment 1: Higher-Order Functions & Key Functions."""

from functools import partial, reduce

RAW = [' alice :92', 'BOB:55', 'charlie:78 ', 'diana:92', 'eve:45']


def parse(raw: str) -> tuple[str, int]:
    name, score = raw.split(':')
    return name.strip().title(), int(score)


def is_passing(record: tuple[str, int]) -> bool:
    return record[1] >= 60


def pipeline(rows: list[str]) -> list[tuple[str, int]]:
    return list(filter(is_passing, map(parse, rows)))


# Comprehension equivalent (usually clearer for inline filter + transform in one pass):
def pipeline_comp(rows: list[str]) -> list[tuple[str, int]]:
    return [rec for row in rows if is_passing(rec := parse(row))]


def leaderboard(records: list[tuple[str, int]]) -> list[tuple[str, int]]:
    return sorted(records, key=lambda r: (-r[1], r[0]))


def top_and_bottom(records: list[tuple[str, int]]) -> tuple[str, str]:
    return max(records, key=lambda r: r[1])[0], min(records, key=lambda r: r[1])[0]


def curve(score: int, bonus: int, cap: int) -> int:
    return min(score + bonus, cap)


if __name__ == '__main__':
    passing = pipeline(RAW)
    assert passing == pipeline_comp(RAW)
    print('pipeline:', passing)
    print('leaderboard:', leaderboard(passing), '| top/bottom:', top_and_bottom(passing))

    total_red = reduce(lambda acc, r: acc + r[1], passing, 0)
    assert total_red == sum(s for _, s in passing)
    curve5 = partial(curve, bonus=5, cap=100)
    print('total:', total_red, '| curved:', list(map(curve5, [s for _, s in passing])))

# Reflection: Prefer `map(parse, RAW)` when applying an existing named function cleanly without
# lambda boilerplate; prefer `[parse(r) for r in RAW]` when mixing transforms with `if` filters.
