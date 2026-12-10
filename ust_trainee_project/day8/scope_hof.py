from collections.abc import Callable
from functools import lru_cache
from typing import Any


# Task 1: LEGB Scope Predictions & Fixes
# Snippet A outputs in order:
# 1. 'enclosing' -> inner() reads x from outer()'s Enclosing scope.
# 2. 'enclosing' -> outer() reads x from its own Local scope.
# 3. 'global'    -> module-level print reads x from Global scope.

# Snippet B explanation:
# Calling add(5) raises UnboundLocalError ('cannot access local variable total
# where it is not associated with a value'). Because 'total = total + n' assigns
# to total inside add(), Python treats total as a Local variable throughout the
# function body under LEGB rules and fails when reading it before assignment.

total: int = 100


def add_with_global(n: int) -> None:
    """Increment module-level total using the global keyword (Version 1)."""
    global total
    total = total + n
    print(total)


def add_pure(current_total: int, n: int) -> int:
    """Return updated total via parameter and return value (Version 2, preferred)."""
    # Better practice: avoids mutating global state, making the function
    # deterministic, reusable, and easy to test in isolation.
    return current_total + n


# Task 2: First-class functions and dispatch table
def apply(func: Callable[[int], int], values: list[int]) -> list[int]:
    """Apply func to every element in values and return the resulting list."""
    return [func(v) for v in values]


def compose(
    f: Callable[[int], int], g: Callable[[int], int]
) -> Callable[[int], int]:
    """Return a composed function h where h(x) = f(g(x)) without using lambda."""

    def composed(x: int) -> int:
        return f(g(x))

    return composed


def build_pipeline(*funcs: Callable[[int], int]) -> Callable[[int], int]:
    """Chain any number of single-argument integer functions left to right."""

    def pipeline(value: int) -> int:
        result = value
        for func in funcs:
            result = func(result)
        return result

    return pipeline


OPERATIONS: dict[str, Callable[[int], int]] = {
    "double": lambda n: n * 2,
    "square": lambda n: n**2,
    "negate": lambda n: -n,
    "abs": abs,
}


def run_operation(name: str, value: int) -> int | None:
    """Look up name in OPERATIONS and execute it on value, or return None."""
    operation = OPERATIONS.get(name)
    if operation is None:
        return None
    return operation(value)


# Stretch: memoize decorator-style function compared with @lru_cache
def memoize(func: Callable[[Any], Any]) -> Callable[[Any], Any]:
    """Cache results of a single-argument function with hashable inputs."""
    cache: dict[Any, Any] = {}

    def wrapper(arg: Any) -> Any:
        if arg not in cache:
            cache[arg] = func(arg)
        return cache[arg]

    return wrapper


@memoize
def slow_square_custom(n: int) -> int:
    """Compute n * n with custom memoization."""
    return n * n


@lru_cache(maxsize=None)
def slow_square_builtin(n: int) -> int:
    """Compute n * n with functools.lru_cache."""
    return n * n


# Reflection: A dispatch table allows adding a new operation by simply adding a
# new key-callable entry to the dictionary without editing conditional branches,
# keeping control flow flat and following the Open/Closed Principle.


if __name__ == "__main__":
    print("add_pure:", add_pure(100, 5))
    print("apply:", apply(lambda n: n * 2, [1, 2, 3, 4]))
    double_then_add1 = compose(lambda n: n + 1, lambda n: n * 2)
    print("compose:", double_then_add1(5))
    pipe = build_pipeline(lambda n: n * 2, lambda n: n + 10, lambda n: n // 3)
    print("pipeline:", pipe(5))
    print("run_operation('double', 7):", run_operation("double", 7))
    print("run_operation('square', 4):", run_operation("square", 4))
    print("run_operation('unknown', 5):", run_operation("unknown", 5))
    print("memoize vs lru_cache:", slow_square_custom(9) == slow_square_builtin(9))