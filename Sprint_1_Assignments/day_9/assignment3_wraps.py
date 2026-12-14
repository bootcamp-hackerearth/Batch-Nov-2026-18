from collections.abc import Callable
from functools import wraps
from typing import Any


def shout(func: Callable[..., Any]) -> Callable[..., Any]:
    """Uppercase the function's output, but lose its metadata."""

    def wrapper(*args: Any, **kwargs: Any) -> str:
        return str(func(*args, **kwargs)).upper()

    return wrapper


def shout_fixed(func: Callable[..., Any]) -> Callable[..., Any]:
    """Same wrapper as ``shout``, but metadata is preserved."""

    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> str:
        return str(func(*args, **kwargs)).upper()

    return wrapper


def grade(score: int) -> str:
    """Convert a score to a letter grade."""
    if score >= 90:
        return "A"
    if score >= 80:
        return "B"
    if score >= 70:
        return "C"
    if score >= 60:
        return "D"
    return "F"


def repeat(times: int) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    """Return a decorator that calls the wrapped function ``times`` times."""

    def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
        """Wrap ``func`` so one call becomes ``times`` calls."""

        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            """Call ``func`` repeatedly and return the last result."""
            result: Any = None
            for _ in range(times):
                result = func(*args, **kwargs)
            return result

        return wrapper

    return decorator


def require_non_empty(func: Callable[..., Any]) -> Callable[..., Any]:
    """Raise ValueError if the first positional argument is ``''``."""

    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        """Check the first argument, then delegate to ``func``."""
        if args and args[0] == "":
            raise ValueError("first argument must not be empty")
        return func(*args, **kwargs)

    return wrapper


@repeat(times=3)
def ping() -> None:
    """Print ``'ping!'`` once per call."""
    print("ping!")


# Prediction: @require_non_empty is the outer decorator, so it runs first and
# raises ValueError for an empty string; @repeat(times=2) never executes, so
# label('') prints nothing at all.
@require_non_empty
@repeat(times=2)
def label(text: str) -> str:
    """Print a label line and return the text."""
    print(f"label: {text!r}")
    return text


def main() -> None:
    broken = shout(grade)
    fixed = shout_fixed(grade)

    print(f"without @wraps: {broken.__name__} / {broken.__doc__}")
    print(f"with @wraps:    {fixed.__name__} / {fixed.__doc__!r}")
    # Output recorded:
    # without @wraps: wrapper / None
    # with @wraps:    grade / 'Convert a score to a letter grade.'

    # Losing __name__/__doc__ breaks tooling such as debuggers and profilers
    # (stack frames all read "wrapper") and pytest test discovery/reporting
    # (every collected test is named "wrapper", so failures are untraceable).

    print()
    print(f"broken(85) -> {broken(85)}")
    print(f"fixed(85)  -> {fixed(85)}")

    print()
    print("ping() -- one call, three pings:")
    ping()

    print()
    print("label('ok') -- one call, two repeats:")
    label("ok")

    print()
    try:
        label("")
    except ValueError as exc:
        print(f"label('') -> ValueError: {exc}")
    # Confirmed the prediction above: only the ValueError printed; no
    # "label: " line appeared, so @repeat(times=2) never ran.


if __name__ == "__main__":
    main()
