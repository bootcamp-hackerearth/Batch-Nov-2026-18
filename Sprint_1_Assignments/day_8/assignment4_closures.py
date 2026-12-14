from collections.abc import Callable


def make_multiplier(factor: int) -> Callable[[int], int]:
    """Return a closure that multiplies its argument by ``factor``."""

    def multiply(value: int) -> int:
        """Multiply ``value`` by the captured factor."""
        return value * factor

    return multiply


def make_validator(
    min_val: int, max_val: int, field: str = "value"
) -> Callable[[int], str]:
    """Return a closure that checks a number against the captured bounds.

    No ``nonlocal`` is needed here: the closure only reads ``min_val``,
    ``max_val``, and ``field``. The bound values never change after the
    factory returns, so rebinding them is not part of the job.
    """

    def validate(value: int) -> str:
        """Return ``'valid'`` or a message describing the failed bound."""
        if value < min_val:
            return f"{field} must be between {min_val} and {max_val}"
        if value > max_val:
            return f"{field} must be between {min_val} and {max_val}"
        return "valid"

    return validate


def make_accumulator(initial: int = 0) -> Callable[[int], int]:
    """Return a closure that keeps a running total starting at ``initial``."""
    total = initial

    def accumulate(amount: int) -> int:
        """Add ``amount`` to the running total and return the new total."""
        nonlocal total
        total += amount
        return total

    return accumulate


def make_logger(prefix: str, *, uppercase: bool = False) -> Callable[[str], None]:
    """Return a closure that prints ``'{prefix}: {message}'``."""

    def log(message: str) -> None:
        """Print ``message`` prefixed with the captured prefix."""
        text = message.upper() if uppercase else message
        print(f"{prefix}: {text}")

    return log


def main() -> None:
    double = make_multiplier(2)
    triple = make_multiplier(3)
    print(f"double(5)        --> {double(5)}")
    print(f"triple(5)        --> {triple(5)}")
    print(f"double(triple(4)) --> {double(triple(4))}")
    print(f"independent      --> double(10)={double(10)}, triple(10)={triple(10)}")

    print()
    validate_score = make_validator(0, 100, "score")
    print(f"validate_score(85)  --> {validate_score(85)!r}")
    print(f"validate_score(105) --> {validate_score(105)!r}")

    print()
    acc = make_accumulator()
    print(f"acc(10) --> {acc(10)}")
    print(f"acc(5)  --> {acc(5)}")
    print(f"acc(20) --> {acc(20)}")

    print()
    info = make_logger("[INFO]")
    error = make_logger("[ERROR]", uppercase=True)
    info("server started")
    error("connection lost")


if __name__ == "__main__":
    main()
