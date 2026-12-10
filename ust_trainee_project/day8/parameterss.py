
from collections.abc import Callable


def greet(name: str, greeting: str = "Hello", *, punctuation: str = "!") -> str:
    """Return a formatted greeting with a keyword-only punctuation mark.

    Args:
        name: Recipient name.
        greeting: Greeting prefix (default 'Hello').
        punctuation: Keyword-only ending punctuation (default '!').

    Returns:
        Formatted greeting string.
    """
    return f"{greeting}, {name}{punctuation}"


def summarise(
    *values: float, label: str = "Values", precision: int = 2
) -> str:
    """Compute count, average, min, and max for variable numeric values.

    Args:
        *values: Variable number of numeric values.
        label: Summary prefix label.
        precision: Number of decimal places to format.

    Returns:
        Formatted summary string.

    Raises:
        ValueError: If no values are provided.
    """
    if not values:
        raise ValueError("At least one numeric value is required")

    count = len(values)
    avg = sum(values) / count
    low = min(values)
    high = max(values)
    return (
        f"{label}: count={count}, "
        f"avg={avg:.{precision}f}, "
        f"min={low:.{precision}f}, "
        f"max={high:.{precision}f}"
    )


def build_record(name: str, **fields: object) -> dict[str, object]:
    """Build a dictionary with 'name' first followed by extra keyword fields.

    Args:
        name: Primary name field.
        **fields: Arbitrary additional key-value fields.

    Returns:
        Dictionary containing 'name' and all provided extra fields.
    """
    record: dict[str, object] = {"name": name}
    record.update(fields)
    return record


def call_all(*funcs: Callable[[int], object], value: int) -> list[object]:
    """Call each provided callable with value and collect the results.

    Args:
        *funcs: Variable number of single-argument callables.
        value: Keyword-only integer argument passed to each callable.

    Returns:
        List of return values from calling each function.
    """
    return [func(value) for func in funcs]


# Stretch: forward(**kwargs) and wrapper using ** unpacking
def forward(**kwargs: object) -> None:
    """Print keyword arguments as sorted 'key=value' lines."""
    for key in sorted(kwargs):
        print(f"{key}={kwargs[key]}")


def forward_with_defaults(**kwargs: object) -> None:
    """Forward caller kwargs along with three fixed keyword arguments."""
    forward(**kwargs, env="prod", version="1.0", active=True)


# Reflection: *args collects extra positional arguments into a tuple because
# positional arguments form an ordered, fixed sequence that should remain
# immutable inside the function. **kwargs collects extra keyword arguments into
# a dict because keyword arguments are named key-value pairs accessed by name.


if __name__ == "__main__":
    print(greet("Alice"))
    print(greet("Bob", "Hi"))
    print(greet("Charlie", punctuation="."))
    print(summarise(85, 92, 55, 78))
    print(summarise(60, 70, label="Scores"))
    print(build_record("Alice", score=92, city="Chennai", grade="A"))
    print(call_all(str, float, bool, value=1))
    forward_with_defaults(batch="Sprint1", trainees=25)