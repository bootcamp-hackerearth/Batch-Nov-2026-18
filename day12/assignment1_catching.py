"""Day 12 Assignment 1: Exception Hierarchy & try/except/else/finally."""

from collections.abc import Callable
from functools import wraps
from pathlib import Path
from typing import Any, TypeVar

F = TypeVar('F', bound=Callable[..., Any])


def demonstrate_everyday_exceptions() -> None:
    """Catch six common exceptions individually, plus LookupError parent demo."""
    checks: list[tuple[type[Exception], Callable[[], Any]]] = [
        (ValueError, lambda: int('abc')),
        (TypeError, lambda: len(42)),  # type: ignore[arg-type]
        (KeyError, lambda: {'a': 1}['missing']),
        (IndexError, lambda: [1, 2][9]),
        (AttributeError, lambda: 'hi'.append('!')),  # type: ignore[attr-defined]
        (FileNotFoundError, lambda: open('missing_file_xyz.txt')),
    ]
    for exc_type, fn in checks:
        try:
            fn()
        except exc_type as e:
            print(f'{type(e).__name__}: {e}')

    # KeyError and IndexError share parent LookupError, so catching LookupError catches both:
    for fn in (lambda: {'a': 1}['missing'], lambda: [1, 2][9]):
        try:
            fn()
        except LookupError as e:
            print('LookupError caught:', type(e).__name__)


def safe_load(path: str) -> list[int]:
    """Load ints using try/except/else/finally (FileNotFoundError propagates to caller)."""
    f = open(path)
    try:
        scores = [int(line) for line in f.read().splitlines() if line.strip()]
    except ValueError as e:
        print(f'corrupt file: {e}')
        return []
    else:
        print(f'{len(scores)} scores loaded')
        return scores
    finally:
        f.close()
        print('closed')  # Always runs, even after return!


def retry(times: int = 3) -> Callable[[F], F]:
    """Stretch: retry decorator factory if result is []."""
    def decorator(func: F) -> F:
        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            res: Any = []
            for _ in range(times):
                res = func(*args, **kwargs)
                if res != []:
                    return res
            return res
        return wrapper  # type: ignore[return-value]
    return decorator


if __name__ == '__main__':
    demonstrate_everyday_exceptions()
    base = Path(__file__).parent
    good, bad = base / '_tmp_good.txt', base / '_tmp_bad.txt'
    good.write_text('92\n55\n78\n'); bad.write_text('92\nbad\n')
    try:
        print('good ->', safe_load(str(good)))
        print('bad  ->', retry(times=3)(safe_load)(str(bad)))
        try:
            safe_load(str(base / 'none.txt'))
        except FileNotFoundError as e:
            print('Propagated:', type(e).__name__)
    finally:
        good.unlink(missing_ok=True); bad.unlink(missing_ok=True)

# Reflection: Success code placed inside `try` can raise an accidental ValueError that gets
# wrongly caught by `except ValueError:` and reported as 'corrupt file' instead of failing loudly.
