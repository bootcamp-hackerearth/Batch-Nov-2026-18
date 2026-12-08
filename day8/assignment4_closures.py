"""Day 8 Assignment 4: Closures, Factory Functions, and nonlocal."""

from collections.abc import Callable
from typing import Any


def make_multiplier(factor: int) -> Callable[[int], int]:
    """Return a closure that multiplies its argument by factor."""

    def multiply(value: int) -> int:
        return value * factor

    return multiply


def make_validator(min_val: int, max_val: int, field: str = 'value') -> Callable[[int], str]:
    """Return a range-checking closure. No nonlocal needed (variables are read-only)."""

    def validate(num: int) -> str:
        # Enclosing vars (min_val, max_val, field) are only read, never rebound, so nonlocal is unnecessary.
        if min_val <= num <= max_val:
            return 'valid'
        return f'{field} must be between {min_val} and {max_val}'

    return validate


def make_accumulator(initial: int = 0) -> Callable[[int], int]:
    """Return a stateful closure tracking a running total via nonlocal."""
    total = initial

    def add(amount: int) -> int:
        nonlocal total
        total += amount
        return total

    return add


def make_logger(prefix: str, *, uppercase: bool = False) -> Callable[[str], None]:
    """Return a printing logger closure configured with prefix and case handling."""

    def log(message: str) -> None:
        text = message.upper() if uppercase else message
        print(f'{prefix}: {text}')

    return log


def memoised(func: Callable[..., Any]) -> Callable[..., Any]:
    """Stretch: general-purpose memoisation closure logging cache hits."""
    cache: dict[tuple[Any, ...], Any] = {}

    def wrapper(*args: Any) -> Any:
        if args in cache:
            print(f'Cache hit for {func.__name__}{args}')
            return cache[args]
        result = func(*args)
        cache[args] = result
        return result

    return wrapper


def main() -> None:
    """Run all Day 8 Assignment 4 demonstrations."""
    double = make_multiplier(2)
    triple = make_multiplier(3)
    print('double(5) ->', double(5), '| triple(5) ->', triple(5), '| double(triple(4)) ->', double(triple(4)))

    validate_score = make_validator(0, 100, 'score')
    print('validate_score(85)  ->', repr(validate_score(85)))
    print('validate_score(105) ->', repr(validate_score(105)))

    acc = make_accumulator()
    print('acc(10), acc(5), acc(20) ->', acc(10), acc(5), acc(20))

    info = make_logger('[INFO]')
    error = make_logger('[ERROR]', uppercase=True)
    info('server started')
    error('connection lost')

    @memoised
    def compute(x: int) -> int:
        return x * x

    print('First compute(9)  ->', compute(9))
    print('Second compute(9) ->', compute(9))


if __name__ == '__main__':
    main()

# Reflection:
# In `make_accumulator()`, `total` lives in the Enclosing (`E`) scope. Because `total += amount`
# assigns to `total`, the LEGB rule treats `total` as Local (`L`) unless `nonlocal total` is
# declared, triggering `UnboundLocalError` when Python tries to read the unassigned local `total`
# before adding `amount`.
