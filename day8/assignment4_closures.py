"""Day 8 Assignment 4: Closures, Factory Functions & nonlocal."""

from collections.abc import Callable
from typing import Any


def make_multiplier(factor: int) -> Callable[[int], int]:
    """Return a closure that multiplies inputs by factor."""
    def multiply(x: int) -> int:
        return x * factor
    return multiply


def make_validator(min_val: int, max_val: int, field: str = 'value') -> Callable[[int], str]:
    """Return a validator closure (no nonlocal needed — variables are only read)."""
    def validate(x: int) -> str:
        return 'valid' if min_val <= x <= max_val else f'{field} must be between {min_val} and {max_val}'
    return validate


def make_accumulator(initial: int = 0) -> Callable[[int], int]:
    """Return a stateful running-total closure using nonlocal."""
    total = initial
    def add(amount: int) -> int:
        nonlocal total
        total += amount
        return total
    return add


def make_logger(prefix: str, *, uppercase: bool = False) -> Callable[[str], None]:
    """Return a configured printer closure."""
    def log(msg: str) -> None:
        print(f"{prefix}: {msg.upper() if uppercase else msg}")
    return log


def memoised(func: Callable[..., Any]) -> Callable[..., Any]:
    """Stretch: memoisation closure that logs cache hits."""
    cache: dict[tuple[Any, ...], Any] = {}
    def wrapper(*args: Any) -> Any:
        if args in cache:
            print(f'Cache hit for {func.__name__}{args}')
            return cache[args]
        cache[args] = func(*args)
        return cache[args]
    return wrapper


if __name__ == '__main__':
    double, triple = make_multiplier(2), make_multiplier(3)
    print('Multipliers:', double(5), triple(5), double(triple(4)))

    validate_score = make_validator(0, 100, 'score')
    print('Validator  :', validate_score(85), '|', validate_score(105))

    acc = make_accumulator()
    print('Accumulator:', acc(10), acc(5), acc(20))

    info, error = make_logger('[INFO]'), make_logger('[ERROR]', uppercase=True)
    info('server started'); error('connection lost')

    @memoised
    def sq(x: int) -> int: return x * x
    print('Memoised   :', sq(9), sq(9))

# Reflection: Under LEGB, `total += amount` marks `total` as Local unless `nonlocal total`
# is declared, causing UnboundLocalError when Python reads the unassigned local `total`.
