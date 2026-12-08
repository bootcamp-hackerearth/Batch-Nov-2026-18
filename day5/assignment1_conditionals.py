"""Day 5 Assignment 1: Conditionals, Ternary Overrides, and Guard Clauses."""

from typing import Any


def shipping_fee(weight_kg: float, destination: str) -> float:
    """Calculate courier shipping fee based on weight and destination zone.

    Args:
        weight_kg: Parcel weight in kilograms (must be > 0).
        destination: One of 'local', 'national', or 'international'.

    Returns:
        Shipping fee in INR as a float.

    Raises:
        ValueError: If weight_kg <= 0 or destination is unknown.
    """
    if weight_kg <= 0:
        raise ValueError(f'weight_kg must be positive, got {weight_kg}')

    dest = destination.strip().lower()
    if dest == 'local':
        return 50.0
    elif dest == 'national':
        if weight_kg <= 5:
            return 80.0
        elif weight_kg <= 10:
            return 120.0
        else:
            return 180.0
    elif dest == 'international':
        return 500.0 + (30.0 * weight_kg)
    else:
        raise ValueError(f'Unknown destination {destination!r}')


def signal_action(colour: str, is_emergency: bool = False) -> str:
    """Return the required driver action for a traffic signal and emergency flag.

    Args:
        colour: Signal colour ('red', 'amber', 'green', or other).
        is_emergency: Whether an emergency vehicle is present.

    Returns:
        Instruction string for the driver.
    """
    normal_action = {
        'red': 'Stop',
        'amber': 'Prepare to stop',
        'green': 'Go',
    }.get(colour.strip().lower(), 'Stop and assess')

    return 'Yield to emergency vehicle' if is_emergency else normal_action


def validate_user_clean(user: Any) -> str:
    """Validate a user dictionary using flat guard clauses (depth <= 1).

    Args:
        user: Candidate user payload.

    Returns:
        Validation verdict string matching legacy validate_user behaviour plus Stretch name check.
    """
    if user is None:
        return 'no user'
    if not isinstance(user, dict):
        return 'not a dict'
    # Stretch: check non-empty 'name' key without adding nested blocks
    if not str(user.get('name', '')).strip():
        return 'invalid name'
    if 'email' not in user or '@' not in str(user.get('email', '')):
        return 'invalid email'
    if int(user.get('age', 0)) < 18:
        return 'underage'
    return 'valid'


def main() -> None:
    """Run all Day 5 Assignment 1 demonstrations."""
    print("shipping_fee(3.0, 'local') ->", shipping_fee(3.0, 'local'))
    print("shipping_fee(3.0, 'national') ->", shipping_fee(3.0, 'national'))
    print("shipping_fee(7.5, 'national') ->", shipping_fee(7.5, 'national'))
    print("shipping_fee(2.0, 'international') ->", shipping_fee(2.0, 'international'))
    try:
        shipping_fee(5.0, 'express')
    except ValueError as exc:
        print("shipping_fee(5.0, 'express') ->", exc)

    print("signal_action('AMBER') ->", signal_action('AMBER'))
    print("signal_action('green', True) ->", signal_action('green', is_emergency=True))

    samples: list[Any] = [
        None,
        'alice',
        {'name': '  ', 'email': 'a@b.com', 'age': 20},
        {'name': 'Alice', 'email': 'bad-email', 'age': 20},
        {'name': 'Alice', 'email': 'a@b.com', 'age': 16},
        {'name': 'Alice', 'email': 'a@b.com', 'age': 21},
    ]
    for sample in samples:
        print(f'validate_user_clean({sample!r}) -> {validate_user_clean(sample)!r}')


if __name__ == '__main__':
    main()

# Reflection:
# Guard clauses handle edge and error cases immediately at the top of a function, keeping the
# main happy path unindented at the bottom. Each failure branch sits beside its condition
# instead of buried inside four levels of indentation, making every branch straightforward to read
# and unit test independently.
