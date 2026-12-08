from collections.abc import Callable
from functools import wraps
import traceback
from typing import Any, TypeVar

F = TypeVar('F', bound=Callable[..., Any])


def set_percentage(value: float) -> float:
    """Validate that value is between 0 and 100 inclusive."""
    if not 0 <= value <= 100:
        raise ValueError(f'percentage must be 0-100, got {value}')
    return float(value)


def withdraw(balance: float, amount: float) -> float:
    """Withdraw amount from balance, failing fast on negative or excessive requests."""
    if amount < 0:
        raise ValueError(f'withdrawal amount cannot be negative, got {amount}')
    if amount > balance:
        raise ValueError(f'insufficient funds: balance {balance:.1f}, requested {amount:.1f}')
    return balance - amount


def parse_config(text: str) -> dict[str, str]:
    """Parse 'key=value' lines, translating ValueError with `from e` chaining."""
    result: dict[str, str] = {}
    for line in text.splitlines():
        if not line.strip():
            continue
        try:
            key, val = line.split('=', maxsplit=1)
        except ValueError as e:
            raise RuntimeError(f'config line invalid: {line!r}') from e
        result[key.strip()] = val.strip()
    return result


def parse_config_quiet(text: str) -> dict[str, str]:
    """Same parser using `from None` to suppress the underlying cause chain."""
    result: dict[str, str] = {}
    for line in text.splitlines():
        if not line.strip():
            continue
        try:
            key, val = line.split('=', maxsplit=1)
        except ValueError:
            raise RuntimeError(f'config line invalid: {line!r}') from None
        result[key.strip()] = val.strip()
    return result


# Use `from e` by default for internal/debugging layers so root cause survives.
# Use `from None` only at clean user boundaries where low-level internals add noise.

# Recorded chained traceback from parse_config('port 8080'):
# ValueError: not enough values to unpack (expected 2, got 1)
# The above exception was the direct cause of the following exception:
# RuntimeError: config line invalid: 'port 8080'

# Recorded quiet traceback from parse_config_quiet('port 8080'):
# RuntimeError: config line invalid: 'port 8080'


def audit(func: F) -> F:
    """Log failure and bare-raise so the original traceback stays intact."""

    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        try:
            return func(*args, **kwargs)
        except Exception:
            print(f'FAILED in {func.__name__}')
            raise

    return wrapper  # type: ignore[return-value]


@audit
def divide(a: int, b: int) -> float:
    return a / b


# Stretch: Handler ordering rule (child exceptions BEFORE parent Exception)
# Broken ordering (dead handler):
#   try:
#       int('oops')
#   except Exception:          # <-- swallows ValueError FIRST!
#       print('generic handler')
#   except ValueError:         # <-- unreachable dead code
#       print('value handler')
def classify_input_fixed(raw: str) -> str:
    """Fixed handler order: narrow ValueError before broader Exception."""
    try:
        return str(int(raw))
    except ValueError:
        return 'narrow: bad integer'
    except Exception:
        return 'broad: unexpected error'


def main() -> None:
    print('set_percentage(85) ->', set_percentage(85))
    print('withdraw(100, 40) ->', withdraw(100, 40))

    for call in (lambda: withdraw(100, -10), lambda: withdraw(100, 250)):
        try:
            call()
        except ValueError as exc:
            print('withdraw error ->', exc)

    try:
        parse_config('host=localhost\nport 8080')
    except RuntimeError:
        print('\nChained traceback (from e):\n' + traceback.format_exc().strip())

    try:
        parse_config_quiet('port 8080')
    except RuntimeError:
        print('\nQuiet traceback (from None):\n' + traceback.format_exc().strip())

    try:
        divide(10, 0)
    except ZeroDivisionError:
        print('\nBare raise preserved original ZeroDivisionError at divide()!')

    print('Fixed handler order result ->', classify_input_fixed('abc'))


if __name__ == '__main__':
    main()

# Reflection:
# If a config loader wraps JSON/file parsing failures with `from None`, a production crash
# reports only "failed to load config" while hiding whether the root cause was a missing
# file (`FileNotFoundError`), bad syntax (`JSONDecodeError`), or bad port integer (`ValueError`),
# forcing engineers to waste hours reproducing what the original exception already knew.
