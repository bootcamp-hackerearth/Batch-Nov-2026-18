"""Day 5 Assignment 1: Conditionals, Ternary & Guard Clauses."""

from typing import Any


def shipping_fee(weight_kg: float, destination: str) -> float:
    """Calculate shipping fee by destination and weight tier.

    Args:
        weight_kg: Positive parcel weight in kg.
        destination: 'local', 'national', or 'international'.
    Returns:
        Fee in INR.
    Raises:
        ValueError: On weight_kg <= 0 or unknown destination.
    """
    if weight_kg <= 0:
        raise ValueError(f'Invalid weight: {weight_kg}')
    dest = destination.strip().lower()
    if dest == 'local':
        return 50.0
    elif dest == 'national':
        if weight_kg <= 5:
            return 80.0
        elif weight_kg <= 10:
            return 120.0
        return 180.0
    elif dest == 'international':
        return 500.0 + 30.0 * weight_kg
    raise ValueError(f'Unknown destination {destination!r}')


def signal_action(colour: str, is_emergency: bool = False) -> str:
    """Return driver action, overriding first with emergency ternary.

    Args:
        colour: Signal colour name.
        is_emergency: Emergency vehicle flag.
    Returns:
        Action string.
    """
    actions = {'red': 'Stop', 'amber': 'Prepare to stop', 'green': 'Go'}
    action = actions.get(colour.strip().lower(), 'Stop and assess')
    return 'Yield to emergency vehicle' if is_emergency else action


def validate_user_clean(user: Any) -> str:
    """Validate user dict with flat guard clauses plus Stretch non-empty name check.

    Args:
        user: User payload object.
    Returns:
        Status string ('valid' or reason).
    """
    if user is None:
        return 'no user'
    if not isinstance(user, dict):
        return 'not a dict'
    if not str(user.get('name', '')).strip():
        return 'invalid name'
    if 'email' not in user or '@' not in str(user.get('email', '')):
        return 'invalid email'
    if int(user.get('age', 0)) < 18:
        return 'underage'
    return 'valid'


if __name__ == '__main__':
    print(shipping_fee(3.0, 'local'), shipping_fee(7.5, 'national'), shipping_fee(2.0, 'international'))
    print(signal_action('AMBER'), '|', signal_action('green', is_emergency=True))
    print(validate_user_clean({'name': 'Alice', 'email': 'a@b.com', 'age': 21}), '|', validate_user_clean({'name': '', 'email': 'a@b.com', 'age': 21}))

# Reflection: Guard clauses catch bad cases early at indentation level 1, leaving the happy path
# flat and making every failure branch straightforward to read and test individually.
