from functools import reduce

RAW = [" alice :92", "BOB:55", "charlie:78 ", "diana:92", "eve:45"]


def parse(raw: str) -> tuple[str, int]:
    """Turn a raw ``'name:score'`` string into a clean ``(name, score)`` tuple."""
    name, score = raw.split(":")
    return name.strip().title(), int(score)


def is_passing(record: tuple[str, int]) -> bool:
    """Return True when the record's score is at least 60."""
    _, score = record
    return score >= 60


def pipeline(data: list[str]) -> list[tuple[str, int]]:
    """Parse every raw record with ``map`` and keep the passing ones."""
    return list(filter(is_passing, map(parse, data)))


def pipeline_comprehension(data: list[str]) -> list[tuple[str, int]]:
    """The same pipeline written as one list comprehension."""
    return [record for raw in data if is_passing(record := parse(raw))]


# The comprehension version reads left to right in one place and the walrus
# avoids parsing each item twice, so I find it clearer than map() + filter().
# The map/filter version is easy to read too, but it makes a reader jump
# between two function names to see the whole flow.


def leaderboard(records: list[tuple[str, int]]) -> list[tuple[str, int]]:
    """Sort by score descending, breaking ties with name ascending."""
    return sorted(records, key=lambda record: (-record[1], record[0]))


def top_and_bottom(records: list[tuple[str, int]]) -> tuple[str, str]:
    """Return the names of the highest and lowest scorers."""
    best = max(records, key=lambda record: record[1])
    worst = min(records, key=lambda record: record[1])
    return best[0], worst[0]


def total_with_reduce(records: list[tuple[str, int]]) -> int:
    """Sum every score with reduce() and an explicit initial value of 0."""
    return reduce(lambda total, record: total + record[1], records, 0)


def main() -> None:
    print(f"parse(' alice :92')  --> {parse(' alice :92')}")
    print(f"pipeline(RAW)        --> {pipeline(RAW)}")
    print(f"comprehension(RAW)   --> {pipeline_comprehension(RAW)}")

    print()
    passing = pipeline(RAW)
    print(f"leaderboard(passing) --> {leaderboard(passing)}")
    print(f"top_and_bottom(...)  --> {top_and_bottom(passing)}")

    reduced_total = total_with_reduce(passing)
    summed_total = sum(score for _, score in passing)
    print(f"reduce total         --> {reduced_total}")
    print(f"sum() total          --> {summed_total}")
    assert reduced_total == summed_total
    print("reduce() and sum() agree")


if __name__ == "__main__":
    main()
