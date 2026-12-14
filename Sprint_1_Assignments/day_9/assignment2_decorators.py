import time
from collections.abc import Callable
from functools import wraps
from typing import Any


def announce(func: Callable[..., Any]) -> Callable[..., Any]:
    """Wrap ``func`` so every call announces its start and end."""

    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        """Print the entry line, call ``func``, then print the exit line."""
        print(f">>> calling {func.__name__}")
        result = func(*args, **kwargs)
        print(f"<<< {func.__name__} done")
        return result

    return wrapper


def greet() -> None:
    """Say hello."""
    print("Hello!")


# Manual decoration: this is exactly what @announce does under the hood.
greet = announce(greet)


@announce
def farewell() -> None:
    """Say goodbye; decorated with the @ syntax instead."""
    print("Goodbye!")


def timer(func: Callable[..., Any]) -> Callable[..., Any]:
    """Time each call to ``func`` and print the elapsed seconds."""
    print(f"decorating {func.__name__}")

    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        """Run ``func`` between two ``perf_counter()`` readings."""
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed = time.perf_counter() - start
        print(f"{func.__name__} took {elapsed:.4f}s")
        return result

    return wrapper


# The "decorating slow_add" line runs once, at definition time, when the
# @timer line executes -- before any slow_add() call. The "slow_add took ..."
# line runs inside wrapper, so it prints on every call.
@timer
def slow_add(a: int, b: int) -> int:
    """Sleep briefly, then add two numbers."""
    time.sleep(0.2)
    return a + b


def main() -> None:
    greet()
    # Captured output:
    # >>> calling greet
    # Hello!
    # <<< greet done

    print()
    farewell()
    # Captured output:
    # >>> calling farewell
    # Goodbye!
    # <<< farewell done
    #
    # The pattern is identical to the manual form: one entry line, the
    # function's own output, then one exit line.

    print()
    # "decorating slow_add" already printed once, at definition time above.
    # Every call below prints its own "slow_add took ..." line instead.
    print(f"slow_add(2, 3) -> {slow_add(2, 3)}")
    print(f"slow_add(10, 20) -> {slow_add(10, 20)}")
    print()
    print("both forms print the same >>> / <<< pattern")


if __name__ == "__main__":
    main()
