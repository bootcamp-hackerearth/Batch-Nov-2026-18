from collections.abc import Callable
from functools import wraps
import time
from typing import Any, TypeVar

F = TypeVar('F', bound=Callable[..., Any])


def announce(func: F) -> F:
    """Log before and after calling the wrapped function."""

    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        print(f'>>> calling {func.__name__}')
        result = func(*args, **kwargs)
        print(f'<<< {func.__name__} done')
        return result

    return wrapper  # type: ignore[return-value]


def greet() -> None:
    print('Hello!')


# Task 1 step 2: Manual decoration
greet = announce(greet)
# Output from calling greet():
# >>> calling greet
# Hello!
# <<< greet done


# Task 1 step 3: @ syntactic sugar (identical behaviour to manual reassignment)
@announce
def farewell() -> None:
    print('Goodbye!')


def timer(func: F) -> F:
    """Measure and print execution time of func using time.perf_counter()."""
    print(f'decorating {func.__name__}')  # Runs once at function definition time

    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed = time.perf_counter() - start
        print(f'{func.__name__} took {elapsed:.4f}s')
        return result

    return wrapper  # type: ignore[return-value]


@timer
def slow_add(a: int, b: int) -> int:
    """Sleep 0.2s and return the sum of a and b."""
    time.sleep(0.2)
    return a + b


# Timing note: 'decorating slow_add' prints BEFORE main() runs, because @timer
# executes once when Python evaluates the def slow_add(...) statement.


# Stretch: call-counting decorator
def count_calls(func: Callable[..., Any]) -> Callable[..., Any]:
    """Track how many times the wrapped function has been called via .calls."""

    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        wrapper.calls += 1  # type: ignore[attr-defined]
        return func(*args, **kwargs)

    wrapper.calls = 0  # type: ignore[attr-defined]
    return wrapper


@count_calls
def ping() -> str:
    return 'pong'


def main() -> None:
    greet()
    farewell()  # Output pattern is identical to greet(): >>> calling ... / body / <<< ... done
    print('slow_add result ->', slow_add(3, 4))

    for _ in range(3):
        ping()
    print('ping.calls ->', ping.calls)  # type: ignore[attr-defined]


if __name__ == '__main__':
    main()

# Reflection:
# Decoration runs once at function definition time (typically when the module is
# imported), before any function is ever invoked. Because decorator body code runs
# at import time, slow I/O or side effects placed outside wrapper() slow down every
# import and run even if the decorated function is never called.
