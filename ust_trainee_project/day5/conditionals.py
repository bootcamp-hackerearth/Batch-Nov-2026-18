def shipping_fee(weight_kg: float, destination: str) -> float:
    """Calculate courier shipping fee based on weight and destination.

    Args:
        weight_kg: Package weight in kilograms (must be > 0).
        destination: Destination type ('local', 'national', or 'international').

    Returns:
        Calculated shipping fee as a float.

    Raises:
        ValueError: If weight_kg <= 0 or destination is unsupported.
    """
    if weight_kg <= 0:
        raise ValueError(f"weight_kg must be positive. Got {weight_kg}")

    dest = destination.strip().lower()
    if dest == "local":
        return 50.0
    elif dest == "national":
        if weight_kg <= 5.0:
            return 80.0
        elif weight_kg <= 10.0:
            return 120.0
        else:
            return 180.0
    elif dest == "international":
        return 500.0 + (30.0 * weight_kg)
    else:
        raise ValueError(f"Unknown destination '{destination}'")


def signal_action(colour: str, is_emergency: bool = False) -> str:
    """Return driver action for a traffic signal, handling emergency override.

    Args:
        colour: Traffic signal colour ('red', 'amber', 'green').
        is_emergency: Whether an emergency vehicle is present.

    Returns:
        Action instruction string.
    """
    override = "Yield to emergency vehicle" if is_emergency else None
    if override is not None:
        return override

    normalized = colour.strip().lower()
    if normalized == "red":
        return "Stop"
    elif normalized == "amber":
        return "Prepare to stop"
    elif normalized == "green":
        return "Go"
    else:
        return "Stop and assess"


def validate_user_clean(user: object) -> str:
    """Validate user dictionary fields using guard clauses with max 1 nesting level.

    Args:
        user: Candidate user object to validate.

    Returns:
        Validation status string ('valid', 'no user', 'not a dict',
        'invalid email', 'underage', or 'missing name').
    """
    if user is None:
        return "no user"
    if not isinstance(user, dict):
        return "not a dict"
    email = user.get("email", "")
    if not isinstance(email, str) or "email" not in user or "@" not in email:
        return "invalid email"
    if user.get("age", 0) < 18:
        return "underage"
    name = user.get("name", "")
    if not isinstance(name, str) or "name" not in user or not name.strip():
        return "missing name"
    return "valid"


# Reflection: Guard clauses flatten nested if/else blocks by exiting early on
# invalid states, keeping the main success path clear and making each validation
# case easy to read and test independently.


if __name__ == "__main__":
    print(shipping_fee(3.0, "local"))
    print(shipping_fee(3.0, "national"))
    print(shipping_fee(7.5, "national"))
    print(shipping_fee(2.0, "international"))
    print(signal_action("red", True))
    print(signal_action("GREEN"))
    print(
        validate_user_clean(
            {"name": "Alice", "email": "alice@gmail.com", "age": 22}
        )
    )