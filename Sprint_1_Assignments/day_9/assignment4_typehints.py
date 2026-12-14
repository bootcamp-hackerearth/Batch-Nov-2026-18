def average(scores: list[int]) -> float:
    """Return the mean of ``scores``."""
    # Return hint float: division always produces a float, even for whole sums.
    return sum(scores) / len(scores)


def tally(grades: list[str]) -> dict[str, int]:
    """Count how often each grade appears."""
    # Return hint dict[str, int]: keys are grade labels, values are counts.
    counts: dict[str, int] = {}
    for grade in grades:
        counts[grade] = counts.get(grade, 0) + 1
    return counts


def parse(raw: str) -> tuple[str, int]:
    """Turn ``'name:score'`` into a ``(name, score)`` tuple."""
    # Return hint tuple[str, int]: the split yields a name and an int score.
    name, score = raw.split(":")
    return name.strip().title(), int(score)


def unique_cities(trainees: list[dict]) -> set[str]:
    """Return the distinct city names in ``trainees``."""
    # Return hint set[str]: set membership removes duplicates by design.
    return {trainee["city"] for trainee in trainees}


def log(message: str) -> None:
    """Print ``message`` and return nothing."""
    # Return hint None: the function only prints, it has no value to hand back.
    print(message)


RAW = [" alice :92", "BOB:55", "charlie:78 ", "diana:92", "eve:45"]


def from_rows(rows: list[str]) -> list[tuple[str, int]]:
    """Parse raw rows into ``(name, score)`` records with ``parse``."""
    return [parse(row) for row in rows]


def summarise(records: list[tuple[str, int]]) -> dict[str, float]:
    """Return ``count``, ``mean``, and ``best`` for ``records``."""
    scores = [score for _, score in records]
    count = len(scores)
    return {
        "count": float(count),
        "mean": sum(scores) / count,
        "best": float(max(scores)),
    }


def main() -> None:
    scores = [85, 92, 55, 78]
    print(f"average({scores}) -> {average(scores)}")

    grades = ["A", "B", "A", "C", "A"]
    print(f"tally({grades}) -> {tally(grades)}")

    print(f"parse(' alice :92') -> {parse(' alice :92')}")

    trainees = [
        {"city": "Chennai"},
        {"city": "Mumbai"},
        {"city": "Chennai"},
    ]
    print(f"unique_cities({trainees!r}) -> {unique_cities(trainees)}")

    result = log("logged")
    print(f"log('logged') returned {result!r}")

    print()
    records = from_rows(RAW)
    print(f"from_rows(RAW) -> {records}")
    print(f"summarise(from_rows(RAW))")
    print(f"--> {summarise(records)}")

    # Editor before running: the type checker flags summarise('oops') because
    # str is not list[tuple[str, int]] -- the call is underlined before the
    # code ever runs.
    # Python at runtime: hints are not enforced, so the call is accepted and
    # then fails inside summarise with ValueError: not enough values to unpack
    # (expected 2, got 1), because it iterates over the characters of 'oops'.
    print()
    try:
        summarise("oops")
    except ValueError as exc:
        print(f"summarise('oops') -> ValueError: {exc}")


if __name__ == "__main__":
    main()
