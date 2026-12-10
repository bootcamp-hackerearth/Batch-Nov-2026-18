from collections.abc import Callable
import time
from typing import Any


def announce(func: Callable[..., Any]) -> Callable[..., Any]:
    """Wrap func to announce entry and completion around each call."""

    def wrapper(*args: Any, **kwargs: Any) -> Any:
        print(f">>> calling {func.__name__}")
        result = func(*args, **kwargs)
        print(f"<<< {func.__name__} done")
        return result

    return wrapper


def greet() -> str:
    """Print a greeting message."""
    print("Hello!")
    return "Hello!"


# Manual decoration (Task 1.2):
greet = announce(greet)
# Captured output when calling greet():
# >>> calling greet
# Hello!
# <<< greet done


@announce
def farewell() -> str:
    """Print a farewell message using @announce sugar."""
    print("Goodbye!")
    return "Goodbye!"


# Confirmed: Calling farewell() produces the exact same output pattern:
# >>> calling farewell
# Goodbye!
# <<< farewell done


def timer(func: Callable[..., Any]) -> Callable[..., Any]:
    """Measure and print execution duration of func on each call."""
    print(f"decorating {func.__name__}")

    def wrapper(*args: Any, **kwargs: Any) -> Any:
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed = time.perf_counter() - start
        print(f"{func.__name__} took {elapsed:.4f}s")
        return result

    return wrapper


@timer
def slow_add(a: int, b: int) -> int:
    """Sleep 0.2s and return a + b."""
    time.sleep(0.2)
    return a + b


# Note on timing of 'decorating slow_add':
# 'decorating slow_add' prints ONCE at function definition/import time before
# slow_add() is ever called, whereas 'slow_add took X.XXXXs' prints on every call.


# Stretch: count_calls decorator tracking call count on wrapper.calls
def count_calls(func: Callable[..., Any]) -> Callable[..., Any]:
    """Track total invocations of func in wrapper.calls."""

    def wrapper(*args: Any, **kwargs: Any) -> Any:
        wrapper.calls += 1  # type: ignore[attr-defined]
        return func(*args, **kwargs)

    wrapper.calls = 0  # type: ignore[attr-defined]
    return wrapper


@count_calls
def sample_ping() -> str:
    """Return 'pong' while counting calls."""
    return "pong"


# Reflection: Decoration executes once when Python evaluates the def statement
# (at module import time), not when the decorated function is invoked. Therefore,
# any code placed in the decorator body outside the wrapper runs immediately on
# import and should never perform slow I/O or per-call side effects.


if __name__ == "__main__":
    greet()
    farewell()
    print("slow_add result:", slow_add(3, 4))
    sample_ping()
    sample_ping()
    sample_ping()
    print("sample_ping.calls:", sample_ping.calls)  # type: ignore[attr-defined]