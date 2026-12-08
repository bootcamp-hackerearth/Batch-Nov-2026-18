"""Day 9 Assignment 2: Writing Decorators from Scratch."""

from collections.abc import Callable
from functools import wraps
import time
from typing import Any, TypeVar

F = TypeVar('F', bound=Callable[..., Any])


def announce(func: F) -> F:
    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        print(f'>>> calling {func.__name__}')
        res = func(*args, **kwargs)
        print(f'<<< {func.__name__} done')
        return res

    return wrapper  # type: ignore[return-value]


def greet() -> None:
    print('Hello!')


greet = announce(greet)  # Manual decoration -> >>> calling greet / Hello! / <<< greet done


@announce
def farewell() -> None:  # @ syntax produces the exact same output pattern as manual announce()
    print('Goodbye!')


def timer(func: F) -> F:
    print(f'decorating {func.__name__}')  # Runs once at definition time, before any call!

    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        t0 = time.perf_counter()
        res = func(*args, **kwargs)
        print(f'{func.__name__} took {time.perf_counter() - t0:.4f}s')
        return res

    return wrapper  # type: ignore[return-value]


@timer
def slow_add(a: int, b: int) -> int:
    time.sleep(0.2)
    return a + b


def count_calls(func: Callable[..., Any]) -> Callable[..., Any]:
    """Stretch: count calls on wrapper.calls."""
    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        wrapper.calls += 1  # type: ignore[attr-defined]
        return func(*args, **kwargs)

    wrapper.calls = 0  # type: ignore[attr-defined]
    return wrapper


@count_calls
def ping() -> str:
    return 'pong'


if __name__ == '__main__':
    greet()
    farewell()
    print('slow_add:', slow_add(3, 4))
    ping(); ping(); ping()
    print('ping.calls:', ping.calls)  # type: ignore[attr-defined]

# Reflection: Decoration runs once at function definition time (on import), before any call.
# Placing slow setup or I/O in a decorator body slows module imports even if never called.
