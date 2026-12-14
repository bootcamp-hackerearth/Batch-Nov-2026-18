import traceback
from functools import wraps


def set_percentage(value: float) -> float:
    if not 0 <= value <= 100:
        raise ValueError(f"percentage must be between 0 and 100, got {value}")
    return value


def withdraw(balance: float, amount: float) -> float:
    if amount < 0:
        raise ValueError(f"amount must not be negative, got {amount}")
    if amount > balance:
        raise ValueError(
            f"insufficient funds: balance {float(balance)}, "
            f"requested {float(amount)}"
        )
    return balance - amount


def parse_config(text: str) -> dict:
    config = {}
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            key, value = line.split("=")
        except ValueError as e:
            raise RuntimeError(f"config line invalid: {line}") from e
        config[key.strip()] = value.strip()
    return config


# Chained traceback, two linked parts:
# Traceback (most recent call last):
#   File "assignment2_raising.py", line 29, in parse_config
#     key, value = line.split("=")
# ValueError: not enough values to unpack (expected 2, got 1)
#
# The above exception was the direct cause of the following exception:
#
# Traceback (most recent call last):
#   File "assignment2_raising.py", line 120, in main
#     parse_config("host=localhost\nport")
#   File "assignment2_raising.py", line 31, in parse_config
#     raise RuntimeError(f"config line invalid: {line}") from e
# RuntimeError: config line invalid: port


def parse_config_quiet(text: str) -> dict:
    config = {}
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            key, value = line.split("=")
        except ValueError:
            raise RuntimeError(f"config line invalid: {line}") from None
        config[key.strip()] = value.strip()
    return config


# from None traceback -- one part, the ValueError and its cause link are gone:
# Traceback (most recent call last):
#   File "assignment2_raising.py", line 125, in main
#     parse_config_quiet("host=localhost\nport")
#   File "assignment2_raising.py", line 61, in parse_config_quiet
#     raise RuntimeError(f"config line invalid: {line}") from None
# RuntimeError: config line invalid: port
#
# Use `from e` when the cause helps diagnosis; use `from None` when the cause
# is an internal detail that would only confuse a public-API caller.


def audit(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except Exception:
            print(f"FAILED in {func.__name__}")
            raise

    return wrapper


# audit's bare `raise` preserves the original traceback (wrapper/load_config
# frames added above it): the parse_config frame and the ValueError cause
# survive intact instead of being replaced by a new exception.
@audit
def load_config(text: str) -> dict:
    return parse_config(text)


def main() -> None:
    print(f"set_percentage(50) -> {set_percentage(50)}")
    try:
        set_percentage(150)
    except ValueError as e:
        print(f"set_percentage(150) -> ValueError: {e}")

    print()
    print(f"withdraw(100, 40) -> {withdraw(100, 40)}")
    try:
        withdraw(100, 250)
    except ValueError as e:
        print(f"withdraw(100, 250) -> ValueError: {e}")
    try:
        withdraw(100, -5)
    except ValueError as e:
        print(f"withdraw(100, -5) -> ValueError: {e}")

    print()
    print(parse_config("host=localhost\nport=8080"))

    try:
        parse_config("host=localhost\nport")
    except RuntimeError:
        traceback.print_exc()

    try:
        parse_config_quiet("host=localhost\nport")
    except RuntimeError:
        traceback.print_exc()

    try:
        load_config("host=localhost\nport")
    except RuntimeError:
        traceback.print_exc()


if __name__ == "__main__":
    main()
