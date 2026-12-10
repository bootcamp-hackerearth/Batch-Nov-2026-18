
from collections.abc import Callable
from typing import Any


def make_multiplier(factor: int) -> Callable[[int], int]:
    """Return a closure that multiplies its integer input by factor."""

    def multiply(value: int) -> int:
        return value * factor

    return multiply


def make_validator(
    min_val: int, max_val: int, field: str = "value"
) -> Callable[[int], str]:
    """Return a range-validation closure without needing nonlocal."""
    # nonlocal is not needed because min_val, max_val, and field are only read
    # from the enclosing scope, never rebound inside validate().

    def validate(value: int) -> str:
        if min_val <= value <= max_val:
            return "valid"
        return f"{field} must be between {min_val} and {max_val}"

    return validate


def make_accumulator(initial: int = 0) -> Callable[[int], int]:
    """Return a closure that maintains and increments a running total."""
    total = initial

    def accumulate(amount: int) -> int:
        nonlocal total
        total += amount
        return total

    return accumulate


def make_logger(
    prefix: str, *, uppercase: bool = False
) -> Callable[[str], None]:
    """Return a closure that prints formatted log messages with prefix."""

    def log(message: str) -> None:
        text = message.upper() if uppercase else message
        print(f"{prefix}: {text}")

    return log


# Stretch: general-purpose memoisation closure printing on cache hits
def memoised(func: Callable[..., Any]) -> Callable[..., Any]:
    """Wrap func in a caching closure that prints when a cache hit occurs."""
    cache: dict[tuple[Any, ...], Any] = {}

    def wrapper(*args: Any) -> Any:
        if args in cache:
            print(f"Cache hit for {args}")
            return cache[args]
        result = func(*args)
        cache[args] = result
        return result

    return wrapper


# Reflection: In make_accumulator(), nonlocal is required because accumulate()
# reassigns total ('total += amount'). Under Python's LEGB rule, any assignment
# inside an inner function makes that variable name Local unless declared
# nonlocal, so omitting nonlocal causes Python to treat total as an
# uninitialised local variable and raise UnboundLocalError.


if __name__ == "__main__":
    double = make_multiplier(2)
    triple = make_multiplier(3)
    print(double(5))
    print(triple(5))
    print(double(triple(4)))

    validate_score = make_validator(0, 100, "score")
    print(validate_score(85))
    print(validate_score(105))

    acc = make_accumulator()
    print(acc(10))
    print(acc(5))
    print(acc(20))

    info = make_logger("[INFO]")
    error = make_logger("[ERROR]", uppercase=True)
    info("server started")
    error("connection lost")