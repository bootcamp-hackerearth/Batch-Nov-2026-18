"""Day 9 Assignment 3: @wraps and Decorator Factories."""

from collections.abc import Callable
from functools import wraps
from typing import Any, TypeVar

F = TypeVar('F', bound=Callable[..., Any])


def shout_no_wraps(func: F) -> F:
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        return func(*args, **kwargs)
    return wrapper  # type: ignore[return-value]


def shout(func: F) -> F:
    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        return func(*args, **kwargs)
    return wrapper  # type: ignore[return-value]


@shout_no_wraps
def broken_grade(score: int) -> str:
    """Convert a score to a letter grade."""
    return 'A' if score >= 90 else 'B'


@shout
def grade(score: int) -> str:
    """Convert a score to a letter grade."""
    return 'A' if score >= 90 else 'B'


# without @wraps: broken_grade.__name__ -> 'wrapper' / __doc__ -> None (breaks Flask route names & stack traces!)
# with @wraps   : grade.__name__        -> 'grade'   / __doc__ -> 'Convert a score to a letter grade.'


def repeat(times: int) -> Callable[[F], F]:
    def decorator(func: F) -> F:
        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            res = None
            for _ in range(times):
                res = func(*args, **kwargs)
            return res
        return wrapper  # type: ignore[return-value]
    return decorator


def require_non_empty(func: F) -> F:
    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        if args and args[0] == '':
            raise ValueError('first argument must not be empty')
        return func(*args, **kwargs)
    return wrapper  # type: ignore[return-value]


@repeat(times=3)
def ping() -> None:
    print('ping!')


@require_non_empty  # Outer check rejects '' BEFORE repeat() ever runs
@repeat(times=2)
def label(text: str) -> str:
    return text.upper()


@repeat(times=2)  # Stretch reversed: repeat enters loop, checks once on iteration 1 and raises immediately
@require_non_empty
def label_rev(text: str) -> str:
    return text.upper()


if __name__ == '__main__':
    print('no @wraps:', broken_grade.__name__, broken_grade.__doc__, '| @wraps:', grade.__name__, repr(grade.__doc__))
    ping()
    print('label("ok"):', label('ok'))
    for fn in (label, label_rev):
        try:
            fn('')
        except ValueError as e:
            print(fn.__name__, 'raised:', e)

# Reflection: Accepting `*args, **kwargs` lets one wrapper fit any target signature; fixed
# wrapper params raise TypeError at call sites whenever a decorated function takes other args.
