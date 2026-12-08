"""Day 8 Assignment 2: LEGB Scope, First-Class Functions, and Dispatch Tables."""

from collections.abc import Callable
from functools import lru_cache
from typing import TypeVar

T = TypeVar('T')
R = TypeVar('R')

# --- Task 1: LEGB Scope Predictions & Fixes ---
# Snippet A predicted output:
#   Line 1 (inside inner): 'enclosing' -> Enclosing (E) scope; inner defines no x.
#   Line 2 (inside outer): 'enclosing' -> Local (L) scope inside outer.
#   Line 3 (module level): 'global'    -> Global (G) scope.
#
# Snippet B error:
#   UnboundLocalError: cannot access local variable 'total' where it is not associated with a value
#   Because `total = total + n` assigns to `total`, Python marks `total` as LOCAL across
#   the whole function body at compile time, then fails trying to read it before assignment.

global_total: int = 100


def add_global(n: int) -> None:
    """Fix Version 1 (snippet C): mutate global state explicitly with `global`."""
    global global_total
    global_total += n


def add_pure(current_total: int, n: int) -> int:
    """Fix Version 2 (snippet C): pass total as an argument and return the new value."""
    return current_total + n


# Version 2 (`add_pure`) is better practice: passing parameters and returning results avoids
# hidden shared global state, making functions predictable and trivial to unit test.


def apply(func: Callable[[int], int], values: list[int]) -> list[int]:
    """Apply func to every integer in values."""
    return [func(v) for v in values]


def compose(
    f: Callable[[int], int],
    g: Callable[[int], int],
) -> Callable[[int], int]:
    """Return a composed function h where h(x) = f(g(x)) without using lambda."""

    def h(x: int) -> int:
        return f(g(x))

    return h


def build_pipeline(*funcs: Callable[[int], int]) -> Callable[[int], int]:
    """Chain any number of int -> int functions left-to-right."""

    def runner(x: int) -> int:
        result = x
        for fn in funcs:
            result = fn(result)
        return result

    return runner


def double(n: int) -> int:
    return n * 2


def square(n: int) -> int:
    return n * n


def negate(n: int) -> int:
    return -n


OPERATIONS: dict[str, Callable[[int], int]] = {
    'double': double,
    'square': square,
    'negate': negate,
    'abs': abs,
}


def run_operation(name: str, value: int) -> int | None:
    """Look up name in OPERATIONS dispatch table and invoke it, or return None."""
    fn = OPERATIONS.get(name)
    if fn is None:
        return None
    return fn(value)


def memoize(func: Callable[[T], R]) -> Callable[[T], R]:
    """Stretch: closure-based cache wrapper for single-argument hashable calls."""
    cache: dict[T, R] = {}

    def wrapper(arg: T) -> R:
        if arg not in cache:
            cache[arg] = func(arg)
        return cache[arg]

    return wrapper


@memoize
def slow_square_custom(n: int) -> int:
    return n * n


@lru_cache(maxsize=None)
def slow_square_builtin(n: int) -> int:
    return n * n


def main() -> None:
    """Run all Day 8 Assignment 2 demonstrations."""
    add_global(5)
    print('Fix Version 1 (global) ->', global_total)
    print('Fix Version 2 (pure)   ->', add_pure(100, 5))

    print('apply ->', apply(lambda n: n * 2, [1, 2, 3, 4]))
    double_then_add1 = compose(lambda n: n + 1, lambda n: n * 2)
    print('compose(5) ->', double_then_add1(5))

    pipe = build_pipeline(lambda n: n * 2, lambda n: n + 10, lambda n: n // 3)
    print('build_pipeline(5) ->', pipe(5))

    print("run_operation('double', 7)  ->", run_operation('double', 7))
    print("run_operation('square', 4)  ->", run_operation('square', 4))
    print("run_operation('unknown', 5) ->", run_operation('unknown', 5))

    assert slow_square_custom(12) == slow_square_builtin(12)
    print('Stretch memoize matches lru_cache ->', slow_square_custom(12))


if __name__ == '__main__':
    main()

# Reflection:
# With a dispatch table (`OPERATIONS`), adding a new operation only requires adding one new
# `'cube': cube` entry to the dictionary instead of editing and lengthening an `if/elif`
# branch inside `run_operation()`, keeping control logic closed to modification.
