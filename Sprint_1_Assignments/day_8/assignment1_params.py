from collections.abc import Callable


def greet(name: str, greeting: str = "Hello", *, punctuation: str = "!") -> str:
    """Build a greeting string.

    Args:
        name: Person being greeted.
        greeting: Opening word or phrase.
        punctuation: Characters appended after the name; keyword-only.

    Returns:
        The formatted greeting.
    """
    return f"{greeting}, {name}{punctuation}"


def summarise(*values: float, label: str = "Values", precision: int = 2) -> str:
    """Format a one-line summary of the supplied values.

    Args:
        *values: Numbers to summarise.
        label: Prefix for the summary line.
        precision: Decimal places for avg, min, and max.

    Returns:
        A line like ``"Values: count=4, avg=77.50, min=55.00, max=92.00"``.

    Raises:
        ValueError: If no values are given.
    """
    if not values:
        raise ValueError("summarise() needs at least one value")

    count = len(values)
    average = sum(values) / count
    return (
        f"{label}: count={count}, "
        f"avg={average:.{precision}f}, "
        f"min={min(values):.{precision}f}, "
        f"max={max(values):.{precision}f}"
    )


def build_record(name: str, **fields: object) -> dict[str, object]:
    """Return ``name`` first, followed by every extra keyword field."""
    return {"name": name, **fields}


def call_all(*funcs: Callable[[int], object], value: int) -> list[object]:
    """Call each function with the keyword-only ``value`` and collect results."""
    return [func(value) for func in funcs]


def main() -> None:
    print(f"greet('Alice')               -> {greet('Alice')!r}")
    print(f"greet('Bob', 'Hi')           -> {greet('Bob', 'Hi')!r}")
    print(
        "greet('Charlie', punctuation='.') -> " f"{greet('Charlie', punctuation='.')!r}"
    )

    print()
    print(f"summarise(85, 92, 55, 78)    -> {summarise(85, 92, 55, 78)!r}")
    print(
        "summarise(60, 70, label='Scores') -> " f"{summarise(60, 70, label='Scores')!r}"
    )

    print()
    record = build_record("Alice", score=92, city="Chennai", grade="A")
    print(f"build_record('Alice', score=92, city='Chennai', grade='A')")
    print(f"-> {record}")
    print(
        f"call_all(str, float, bool, value=1) -> {call_all(str, float, bool, value=1)}"
    )

    try:
        summarise()
    except ValueError as exc:
        print(f"summarise() -> ValueError: {exc}")


if __name__ == "__main__":
    main()
