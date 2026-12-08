"""Day 8 Assignment 1: Typed Functions & Parameter Kinds."""

from collections.abc import Callable


def greet(name: str, greeting: str = 'Hello', *, punctuation: str = '!') -> str:
    """Return a greeting with keyword-only punctuation."""
    return f'{greeting}, {name}{punctuation}'


def summarise(*values: float, label: str = 'Values', precision: int = 2) -> str:
    """Return formatted count/avg/min/max stats for *values; raise if empty."""
    if not values:
        raise ValueError('At least one value is required')
    fmt = f'.{precision}f'
    avg = sum(values) / len(values)
    return f'{label}: count={len(values)}, avg={avg:{fmt}}, min={min(values):{fmt}}, max={max(values):{fmt}}'


def build_record(name: str, **fields: object) -> dict[str, object]:
    """Return a dict starting with 'name' followed by extra **fields."""
    return {'name': name, **fields}


def call_all(*funcs: Callable[[int], object], value: int) -> list[object]:
    """Call every function with keyword-only integer value and return results."""
    return [fn(value) for fn in funcs]


def forward(**kwargs: object) -> None:
    """Stretch helper: print sorted key=value lines for keyword args."""
    for k in sorted(kwargs):
        print(f'  {k}={kwargs[k]}')


def forward_with_extras(**kwargs: object) -> None:
    """Stretch: forward caller kwargs alongside 3 fixed keys via ** unpacking."""
    forward(**kwargs, env='dev', retries=3, timeout=5)


if __name__ == '__main__':
    print(greet('Alice'), '|', greet('Bob', 'Hi'), '|', greet('Charlie', punctuation='.'))
    print(summarise(85, 92, 55, 78))
    print(summarise(60, 70, label='Scores'))
    print(build_record('Alice', score=92, city='Chennai', grade='A'))
    print(call_all(str, float, bool, value=1))
    print('Stretch forward:'); forward_with_extras(host='localhost', port=5000)

# Reflection: `*args` uses an immutable tuple because positional arguments are a fixed ordered
# stream that should not be resized; `**kwargs` uses a dict for lookup by argument name.
