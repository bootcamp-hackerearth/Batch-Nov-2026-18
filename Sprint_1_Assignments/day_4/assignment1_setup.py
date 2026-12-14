import sys

import pip


def print_environment_info() -> None:
    """Print Python, pip, and virtual-environment details."""
    print(
        "Python: "
        f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
    )
    print(f"pip: {pip.__version__}")
    if sys.prefix != sys.base_prefix:
        print("Environment: virtual environment active")
    else:
        print("Environment: no virtual environment active")


def demonstrate_labels() -> None:
    """Show that two names can label the same list object."""
    a = [1, 2, 3]
    b = a  # b is another label for the same object, not a copy

    # id() exposes the object's identity: equal ids mean one shared object.
    print(f"id(a) == id(b): {id(a) == id(b)}")
    print(f"a == b: {a == b}")

    # Mutating through one label changes the shared object, so the other
    # label sees the change too. This is aliasing, not duplication.
    a[0] = 99
    print(f"a = {a}")
    print(f"b = {b}   # b ALSO changed -- same object")


def append_to_batch(name: str, batch: list[str] = []) -> list[str]:
    """BUG: the default list is created once, when the function is defined."""
    # Every call that omits ``batch`` reuses that same list, so items pile up
    # across calls instead of each call starting empty.
    batch.append(name)
    return batch


def append_to_batch_fixed(name: str, batch: list[str] | None = None) -> list[str]:
    """Fixed: a fresh list is created on every call that omits ``batch``."""
    # None is an immutable sentinel, so it cannot accumulate state. Each call
    # that omits ``batch`` builds a new list; callers can still pass their own.
    if batch is None:
        batch = []
    batch.append(name)
    return batch


def main() -> None:
    print_environment_info()

    print("\n--- labels ---")
    demonstrate_labels()

    print("\n--- mutable default trap ---")
    print("append_to_batch() called twice without passing batch:")
    print(f"Call 1: {append_to_batch('Alice')}")
    print(f"Call 2: {append_to_batch('Bob')}   # Bug: Bob should be alone")

    print("\n--- mutable default fixed ---")
    print("append_to_batch_fixed() called twice:")
    print(f"Call 1: {append_to_batch_fixed('Alice')}")
    print(
        f"Call 2: {append_to_batch_fixed('Bob')}   # Correct: each call gets a fresh list"
    )


if __name__ == "__main__":
    main()
