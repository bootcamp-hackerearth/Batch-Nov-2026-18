from collections.abc import Callable
from functools import wraps
from pathlib import Path
from typing import Any, TypeVar

F = TypeVar('F', bound=Callable[..., Any])


def demonstrate_everyday_exceptions() -> None:
    """Trigger six distinct built-in exceptions and catch each by exact type."""
    try:
        int('not-a-number')
    except ValueError as e:
        print(f'{type(e).__name__}: {e}')

    try:
        _ = len(42)  # type: ignore[arg-type]
    except TypeError as e:
        print(f'{type(e).__name__}: {e}')

    try:
        _ = {'a': 1}['missing']
    except KeyError as e:
        print(f'{type(e).__name__}: {e}')

    try:
        _ = [1, 2][9]
    except IndexError as e:
        print(f'{type(e).__name__}: {e}')

    try:
        'hello'.append('!')  # type: ignore[attr-defined]
    except AttributeError as e:
        print(f'{type(e).__name__}: {e}')

    try:
        with open('does_not_exist_12345.txt') as f:
            f.read()
    except FileNotFoundError as e:
        print(f'{type(e).__name__}: {e}')

    # Catching both KeyError and IndexError via parent LookupError:
    # Both inherit from LookupError (Day 10/12 inheritance), so `except LookupError` catches either.
    for action in (lambda: {'a': 1}['missing'], lambda: [1, 2][9]):
        try:
            action()
        except LookupError as e:
            print(f'LookupError caught {type(e).__name__}: {e}')


def safe_load(path: str) -> list[int]:
    """Load integer scores from path using all four try/except/else/finally blocks."""
    # FileNotFoundError intentionally propagates: the caller passed the path and should
    # decide whether a missing file is fatal or deserves fallback defaults.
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
        print('closed')


# Stretch: retry decorator factory from Day 9
def retry(times: int = 3) -> Callable[[F], F]:
    """Retry a function up to `times` attempts when it returns an empty list."""

    def decorator(func: F) -> F:
        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            result: Any = []
            for attempt in range(1, times + 1):
                result = func(*args, **kwargs)
                if result != []:
                    return result
                print(f'retry {attempt}/{times} returned []')
            return result

        return wrapper  # type: ignore[return-value]

    return decorator


@retry(times=3)
def load_with_retry(path: str) -> list[int]:
    """Wrapped safe_load that retries on empty results."""
    return safe_load(path)


def main() -> None:
    demonstrate_everyday_exceptions()

    base = Path(__file__).parent
    good_file = base / '_tmp_good.txt'
    corrupt_file = base / '_tmp_corrupt.txt'
    good_file.write_text('92\n55\n78\n')
    corrupt_file.write_text('92\nbad\n78\n')

    try:
        print('\nsafe_load(good):')
        # Output proves finally prints 'closed' even though else already executed `return scores`:
        print('result ->', safe_load(str(good_file)))

        print('\nsafe_load(corrupt) with retry:')
        print('result ->', load_with_retry(str(corrupt_file)))

        print('\nsafe_load(missing):')
        try:
            safe_load(str(base / 'missing.txt'))
        except FileNotFoundError as e:
            print(f'Propagated to caller -> {type(e).__name__}: {e.filename}')
    finally:
        good_file.unlink(missing_ok=True)
        corrupt_file.unlink(missing_ok=True)


if __name__ == '__main__':
    main()

# Reflection:
# If post-load success logic (for example computing `int(extra_header)` or parsing a
# follow-up value) sits inside `try` instead of `else`, any `ValueError` thrown by that
# success logic gets silently caught by `except ValueError:` and disguised as 'corrupt file'
# returning `[]`. Moving success-only code to `else` leaves it unguarded so real bugs surface.
