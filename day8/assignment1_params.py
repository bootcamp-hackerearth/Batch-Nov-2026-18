"""Day 8 Assignment 1: Typed Functions and All Five Parameter Kinds."""

from collections.abc import Callable


def greet(name: str, greeting: str = 'Hello', *, punctuation: str = '!') -> str:
    """Build a greeting with an optional greeting word and keyword-only punctuation.

    Args:
        name: Recipient name.
        greeting: Opening salutation (default 'Hello').
        punctuation: Keyword-only ending punctuation mark.

    Returns:
        Formatted greeting string.
    """
    return f'{greeting}, {name}{punctuation}'


def summarise(*values: float, label: str = 'Values', precision: int = 2) -> str:
    """Compute summary statistics over arbitrary float arguments.

    Args:
        *values: One or more numeric values.
        label: Keyword prefix label.
        precision: Decimal places for formatted numbers.

    Returns:
        Summary string with count, avg, min, and max.

    Raises:
        ValueError: If no values are provided.
    """
    if not values:
        raise ValueError('at least one value is required')
    avg = sum(values) / len(values)
    fmt = f'.{precision}f'
    return (
        f'{label}: count={len(values)}, avg={avg:{fmt}}, '
        f'min={min(values):{fmt}}, max={max(values):{fmt}}'
    )


def build_record(name: str, **fields: object) -> dict[str, object]:
    """Create a trainee dictionary with 'name' guaranteed as the first key.

    Args:
        name: Primary trainee name.
        **fields: Arbitrary additional key-value fields.

    Returns:
        Combined dictionary starting with {'name': name}.
    """
    record: dict[str, object] = {'name': name}
    record.update(fields)
    return record


def call_all(*funcs: Callable[[int], object], value: int) -> list[object]:
    """Invoke each callable with the keyword-only integer value and return results.

    Args:
        *funcs: Callables each taking one integer.
        value: Keyword-only integer passed to every callable.

    Returns:
        List of return values in order.
    """
    return [func(value) for func in funcs]


def forward(**kwargs: object) -> None:
    """Stretch helper: print sorted key=value lines for any keyword arguments."""
    for key in sorted(kwargs):
        print(f'{key}={kwargs[key]}')


def forward_with_extras(**kwargs: object) -> None:
    """Stretch: forward caller kwargs alongside three fixed options via ** unpacking."""
    forward(**kwargs, env='dev', retries=3, timeout=5)


def main() -> None:
    """Run all Day 8 Assignment 1 checks."""
    print(greet('Alice'))
    print(greet('Bob', 'Hi'))
    print(greet('Charlie', punctuation='.'))

    print(summarise(85, 92, 55, 78))
    print(summarise(60, 70, label='Scores'))
    print(build_record('Alice', score=92, city='Chennai', grade='A'))
    print(call_all(str, float, bool, value=1))

    print('\nStretch forward_with_extras:')
    forward_with_extras(host='localhost', port=5000)


if __name__ == '__main__':
    main()

# Reflection:
# `*args` receives a fixed, ordered stream of unnamed positional arguments, so an immutable
# `tuple` prevents functions from accidentally resizing callers' positional inputs while
# preserving order. `**kwargs` captures named options, where a `dict` supports instant
# lookup by parameter name.
