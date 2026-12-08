from collections.abc import Callable
from functools import wraps
from typing import Any, TypeVar

F = TypeVar('F', bound=Callable[..., Any])


def shout_no_wraps(func: F) -> F:
    """Wrapper WITHOUT @wraps to show metadata loss."""

    def wrapper(*args: Any, **kwargs: Any) -> Any:
        print('SHOUT:', func.__name__)
        return func(*args, **kwargs)

    return wrapper  # type: ignore[return-value]


def shout(func: F) -> F:
    """Wrapper WITH @wraps(func) to preserve function metadata."""

    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        print('SHOUT:', func.__name__)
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


# Recorded outputs:
# without @wraps: broken_grade.__name__ -> 'wrapper' / broken_grade.__doc__ -> None
# with @wraps:    grade.__name__        -> 'grade'   / grade.__doc__        -> 'Convert a score to a letter grade.'
# Two situations where losing __name__ causes real damage:
# (1) Flask routing collides when multiple endpoints register under the name 'wrapper',
# (2) Stack traces, logs, and help() hide the real failing function name.


def repeat(times: int) -> Callable[[F], F]:
    """Decorator factory: call the decorated function `times` times and return last result."""

    def decorator(func: F) -> F:
        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            result = None
            for _ in range(times):
                result = func(*args, **kwargs)
            return result

        return wrapper  # type: ignore[return-value]

    return decorator


def require_non_empty(func: F) -> F:
    """Raise ValueError if the first positional argument is an empty string."""

    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        if args and args[0] == '':
            raise ValueError('first argument must not be empty')
        return func(*args, **kwargs)

    return wrapper  # type: ignore[return-value]


@repeat(times=3)
def ping() -> None:
    print('ping!')


# Prediction for stacked order (@require_non_empty outside @repeat):
# @require_non_empty wraps the outer layer, so calling label('') raises ValueError
# immediately BEFORE @repeat ever runs its loop.
@require_non_empty
@repeat(times=2)
def label(text: str) -> str:
    print(f'label -> {text}')
    return text.upper()


# Stretch: Reversed stacking (@repeat outside @require_non_empty)
# Prediction: repeat(2) starts its loop first and invokes require_non_empty's wrapper on
# iteration 1. That check runs ONCE and immediately raises ValueError on empty input, so
# the second iteration never executes and label_reversed body never runs.
@repeat(times=2)
@require_non_empty
def label_reversed(text: str) -> str:
    print(f'label_reversed -> {text}')
    return text.upper()


def main() -> None:
    print('without @wraps:', broken_grade.__name__, '/', broken_grade.__doc__)
    print('with @wraps   :', grade.__name__, '/', repr(grade.__doc__))

    ping()
    print('label("ok") ->', label('ok'))

    for fn in (label, label_reversed):
        try:
            fn('')
        except ValueError as exc:
            print(f'{fn.__name__}("") raised ValueError: {exc}')


if __name__ == '__main__':
    main()

# Reflection:
# A decorator wrapper must accept *args and **kwargs so one reusable decorator can
# wrap functions of any parameter signature (0 args, 2 args, keyword args). If a
# wrapper uses a fixed parameter list like def wrapper(), decorating or calling any
# function with a different signature immediately raises TypeError at the call site.
