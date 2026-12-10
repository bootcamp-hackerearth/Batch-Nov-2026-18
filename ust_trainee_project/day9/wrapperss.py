
from collections.abc import Callable
from functools import wraps
from typing import Any


def shout_unwrapped(func: Callable[..., str]) -> Callable[..., str]:
    """Decorator without @wraps that uppercases string return values."""

    def wrapper(*args: Any, **kwargs: Any) -> str:
        return func(*args, **kwargs).upper()

    return wrapper


@shout_unwrapped
def grade_broken(score: int) -> str:
    """Convert a score to a letter grade."""
    return "A" if score >= 90 else "B"


# without @wraps: grade_broken.__name__ -> 'wrapper' / grade_broken.__doc__ -> None


def shout(func: Callable[..., str]) -> Callable[..., str]:
    """Decorator with @wraps preserving metadata while uppercasing results."""

    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> str:
        return func(*args, **kwargs).upper()

    return wrapper


@shout
def grade(score: int) -> str:
    """Convert a score to a letter grade."""
    return "A" if score >= 90 else "B"


# with @wraps: grade.__name__ -> 'grade' / grade.__doc__ -> 'Convert a score to a letter grade.'
# Two tools/situations damaged by losing __name__: (1) debugging stack traces
# and profilers, and (2) auto-generated documentation tools like help() or Sphinx.


def repeat(times: int) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    """Decorator factory calling the wrapped function `times` times."""

    def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            result: Any = None
            for _ in range(times):
                result = func(*args, **kwargs)
            return result

        return wrapper

    return decorator


@repeat(times=3)
def ping() -> str:
    """Print 'ping!' once per invocation."""
    print("ping!")
    return "ping!"


def require_non_empty(func: Callable[..., Any]) -> Callable[..., Any]:
    """Validate that the first positional argument is a non-empty string."""

    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        if not args or not isinstance(args[0], str) or not args[0].strip():
            raise ValueError("First positional argument must be a non-empty string")
        return func(*args, **kwargs)

    return wrapper


# Prediction: Because decorators apply bottom-up and execute top-down on call,
# @require_non_empty runs first and raises ValueError immediately on label(''),
# so @repeat(times=2) never executes.
@require_non_empty
@repeat(times=2)
def label(text: str) -> str:
    """Print and return a formatted label."""
    print(f"Label: {text}")
    return text


# Stretch: Reversed stacking order (@repeat(times=2) outermost, @require_non_empty inner).
# Prediction: repeat's wrapper runs first on call and invokes require_non_empty
# inside iteration 1, which still raises ValueError immediately on the first pass
# (running the check once before aborting).
@repeat(times=2)
@require_non_empty
def label_reversed(text: str) -> str:
    """Print and return a formatted label with reversed decorator order."""
    print(f"Label: {text}")
    return text


# Reflection: A wrapper must accept *args and **kwargs so a single decorator can
# wrap functions with arbitrary signatures. Without *args and **kwargs, calling a
# decorated function with arguments raises a TypeError at the call site because
# wrapper() receives unexpected positional or keyword arguments.


if __name__ == "__main__":
    print("broken:", grade_broken.__name__, grade_broken.__doc__)
    print("fixed:", grade.__name__, grade.__doc__)
    ping()
    label("Sprint 1")