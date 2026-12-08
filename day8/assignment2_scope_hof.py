"""Day 8 Assignment 2: LEGB Scope & First-Class Dispatch Tables."""

from collections.abc import Callable
from functools import lru_cache
from typing import TypeVar

T = TypeVar('T')
R = TypeVar('R')

# Snippet A output: 'enclosing' (E scope), 'enclosing' (L scope in outer), 'global' (G scope).
# Snippet B error: UnboundLocalError — `total = total + n` marks `total` local, read before set.
global_total: int = 100


def add_global(n: int) -> None:
    """Fix 1: reach global_total explicitly with `global`."""
    global global_total
    global_total += n


def add_pure(current_total: int, n: int) -> int:
    """Fix 2 (better practice): pass total as a parameter and return the new value cleanly."""
    return current_total + n


def apply(func: Callable[[int], int], values: list[int]) -> list[int]:
    """Apply func to every element in values."""
    return [func(v) for v in values]


def compose(f: Callable[[int], int], g: Callable[[int], int]) -> Callable[[int], int]:
    """Return h(x) = f(g(x)) without using lambda."""
    def h(x: int) -> int:
        return f(g(x))
    return h


def build_pipeline(*funcs: Callable[[int], int]) -> Callable[[int], int]:
    """Chain any number of functions left-to-right."""
    def run(x: int) -> int:
        for fn in funcs:
            x = fn(x)
        return x
    return run


def double(n: int) -> int: return n * 2
def square(n: int) -> int: return n * n
def negate(n: int) -> int: return -n


OPERATIONS: dict[str, Callable[[int], int]] = {'double': double, 'square': square, 'negate': negate, 'abs': abs}


def run_operation(name: str, value: int) -> int | None:
    """Look up name in OPERATIONS and call it, or return None."""
    fn = OPERATIONS.get(name)
    return fn(value) if fn is not None else None


def memoize(func: Callable[[T], R]) -> Callable[[T], R]:
    """Stretch: closure-based cache matching @lru_cache on 1-arg hashable calls."""
    cache: dict[T, R] = {}
    def wrapper(arg: T) -> R:
        if arg not in cache:
            cache[arg] = func(arg)
        return cache[arg]
    return wrapper


@memoize
def cached_custom(n: int) -> int: return n * n


@lru_cache(maxsize=None)
def cached_stdlib(n: int) -> int: return n * n


if __name__ == '__main__':
    add_global(5)
    print('Scope fixes ->', global_total, '| pure:', add_pure(100, 5))
    print('apply  ->', apply(lambda n: n * 2, [1, 2, 3, 4]))
    print('compose->', compose(lambda n: n + 1, lambda n: n * 2)(5))
    print('pipe   ->', build_pipeline(lambda n: n * 2, lambda n: n + 10, lambda n: n // 3)(5))
    print('ops    ->', run_operation('double', 7), run_operation('square', 4), run_operation('unknown', 5))
    assert cached_custom(12) == cached_stdlib(12)
    print('Stretch memoize matches lru_cache:', cached_custom(12))

# Reflection: A dispatch table lets you add a new operation by inserting one key-function entry
# into OPERATIONS instead of growing and modifying an `if/elif` chain.
