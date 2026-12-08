"""Day 12 Assignment 2: Raising, Bare Re-raise & Exception Chaining."""

from collections.abc import Callable
from functools import wraps
import traceback
from typing import Any, TypeVar

F = TypeVar('F', bound=Callable[..., Any])


def set_percentage(value: float) -> float:
    if not 0 <= value <= 100:
        raise ValueError(f'percentage must be 0-100, got {value}')
    return float(value)


def withdraw(balance: float, amount: float) -> float:
    if amount < 0:
        raise ValueError(f'negative withdrawal: {amount}')
    if amount > balance:
        raise ValueError(f'insufficient funds: balance {balance:.1f}, requested {amount:.1f}')
    return balance - amount


def parse_config(text: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for line in text.splitlines():
        try:
            k, v = line.split('=', maxsplit=1)
        except ValueError as e:
            raise RuntimeError(f'config line invalid: {line!r}') from e  # Preserves forensic cause
        out[k.strip()] = v.strip()
    return out


def parse_config_quiet(text: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for line in text.splitlines():
        try:
            k, v = line.split('=', maxsplit=1)
        except ValueError:
            raise RuntimeError(f'config line invalid: {line!r}') from None  # Suppresses noisy cause
        out[k.strip()] = v.strip()
    return out


# Recorded `from e` parts: ValueError (unpack) -> "direct cause of" -> RuntimeError
# Recorded `from None`  : single RuntimeError without inner cause (use only when cause adds noise)


def audit(func: F) -> F:
    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        try:
            return func(*args, **kwargs)
        except Exception:
            print(f'FAILED in {func.__name__}')
            raise
    return wrapper  # type: ignore[return-value]


def fixed_order_check(raw: str) -> str:
    """Stretch: always put narrow exceptions (ValueError) BEFORE broad ones (Exception)."""
    try:
        return str(int(raw))
    except ValueError:
        return 'bad integer'
    except Exception:
        return 'unexpected'


if __name__ == '__main__':
    print('set_percentage(85):', set_percentage(85), '| withdraw(100,40):', withdraw(100, 40))
    for fn in (lambda: withdraw(100, -10), lambda: withdraw(100, 250)):
        try:
            fn()
        except ValueError as e:
            print('withdraw err:', e)

    for parser in (parse_config, parse_config_quiet):
        try:
            parser('port 8080')
        except RuntimeError:
            print(f'--- {parser.__name__} ---\n' + traceback.format_exc().strip().splitlines()[-1])

    @audit
    def boom(x: int) -> float: return 1 / x
    try:
        boom(0)
    except ZeroDivisionError:
        print('Bare raise kept ZeroDivisionError!')
    print('Order stretch:', fixed_order_check('abc'))

# Reflection: Using `from None` everywhere hides whether a config crash came from a missing file,
# bad syntax, or bad integer conversion, forcing developers to guess blindly in production.
