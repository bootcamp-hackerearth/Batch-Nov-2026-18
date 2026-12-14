from typing import Any


def shipping_fee(weight_kg: float, destination: str) -> float:
    """Calculate the shipping fee for a parcel.

    Args:
        weight_kg: Parcel weight in kilograms; must be greater than zero.
        destination: Shipping zone, one of "local", "national", or
            "international".

    Returns:
        The shipping fee in rupees as a float.

    Raises:
        ValueError: If ``weight_kg`` is zero or negative, or if
            ``destination`` is not a supported zone.
    """
    if weight_kg <= 0:
        raise ValueError("weight_kg must be greater than zero")

    if destination == "local":
        return 50.0
    elif destination == "national":
        if weight_kg <= 5:
            return 80.0
        elif weight_kg <= 10:
            return 120.0
        else:
            return 180.0
    elif destination == "international":
        return 500.0 + 30.0 * weight_kg
    else:
        raise ValueError(f"Unknown destination '{destination}'")


def traffic_signal(colour: str, emergency: bool = False) -> str:
    """Return the driving action for a traffic-light colour.

    Args:
        colour: Light colour, matched case-insensitively.
        emergency: When True, the emergency override takes precedence.

    Returns:
        A short instruction for the driver.
    """
    return (
        "Yield to emergency vehicle."
        if emergency
        else {
            "red": "Stop",
            "amber": "Prepare to stop",
            "green": "Go",
        }.get(colour.strip().lower(), "Stop and assess.")
    )


def validate_user_clean(user: Any) -> str:
    """Validate a user value using guard clauses with nesting depth one.

    Args:
        user: Value to validate; only a dict with a valid email and an
            age of at least 18 passes.

    Returns:
        "valid", "underage", "invalid email", "not a dict", or "no user".
    """
    if user is None:
        return "no user"
    if not isinstance(user, dict):
        return "not a dict"
    if "email" not in user or "@" not in user.get("email", ""):
        return "invalid email"
    if user.get("age", 0) < 18:
        return "underage"
    return "valid"


def main() -> None:
    print(f"shipping_fee(3.0, 'local')         --> {shipping_fee(3.0, 'local')}")
    print(f"shipping_fee(3.0, 'national')      --> {shipping_fee(3.0, 'national')}")
    print(f"shipping_fee(7.5, 'national')      --> {shipping_fee(7.5, 'national')}")
    print(
        "shipping_fee(2.0, 'international') --> "
        f"{shipping_fee(2.0, 'international')}   # 500 + (2 * 30)"
    )
    try:
        shipping_fee(5.0, "express")
    except ValueError as exc:
        print(f"shipping_fee(5.0, 'express')       --> ValueError: {exc}")

    print()
    print(f"traffic_signal('red')        --> {traffic_signal('red')!r}")
    print(f"traffic_signal('GREEN')      --> {traffic_signal('GREEN')!r}")
    print(f"traffic_signal('amber')      --> {traffic_signal('amber')!r}")
    print(f"traffic_signal('purple')     --> {traffic_signal('purple')!r}")
    print(f"traffic_signal('red', True)  --> {traffic_signal('red', True)!r}")

    print()
    cases = [
        None,
        "Alice",
        {},
        {"email": "nope"},
        {"email": "a@b.com"},
        {"email": "a@b.com", "age": 20},
    ]
    for case in cases:
        print(f"validate_user_clean({case!r}) --> {validate_user_clean(case)!r}")


if __name__ == "__main__":
    main()
