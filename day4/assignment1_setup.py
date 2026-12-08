"""Day 4 Assignment 1: Environment Setup and Python Object Model."""

import pip
import sys


def print_environment_info() -> None:
    """Print the active Python version, pip version, and venv status."""
    py_ver = f'{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}'
    in_venv = sys.prefix != sys.base_prefix
    status = 'virtual environment active' if in_venv else 'system Python'
    print(f'Python: {py_ver}')
    print(f'pip: {pip.__version__}')
    print(f'Environment: {status}')


def demonstrate_labels() -> None:
    """Show that two variables pointing to the same list share one object."""
    a = [1, 2, 3]
    b = a  # Both 'a' and 'b' are labels pointing to the same list object
    print('id(a) == id(b):', id(a) == id(b))
    a[0] = 99  # Mutates the shared list object in place
    print("After modifying through 'a':")
    print('a =', a)
    print('b =', b, ' # b ALSO changed -- same object')


def append_to_batch(name: str, batch: list[str] = []) -> list[str]:
    """Demonstrate the mutable default argument bug (do not use in real code).

    Args:
        name: Trainee name to add.
        batch: Shared mutable default list evaluated once at function definition.

    Returns:
        The mutated default list.
    """
    batch.append(name)
    return batch


def append_to_batch_fixed(name: str, batch: list[str] | None = None) -> list[str]:
    """Safely append a trainee name to a batch using the None sentinel pattern.

    Args:
        name: Trainee name to add.
        batch: Optional existing batch list. A fresh list is created when None.

    Returns:
        The updated batch list.
    """
    if batch is None:
        batch = []
    batch.append(name)
    return batch


def demonstrate_refcount() -> None:
    """Stretch: inspect reference counting as names are bound and deleted."""
    items = [10, 20, 30]
    alias = items
    print('Refcount with two names:', sys.getrefcount(items))
    del alias
    print('Refcount after deleting alias:', sys.getrefcount(items))
    # Python frees an object automatically once its reference count drops to zero.


def main() -> None:
    """Run all Day 4 Assignment 1 demonstrations."""
    print_environment_info()
    print()
    demonstrate_labels()
    print()
    print('append_to_batch() called twice without passing batch:')
    print('Call 1:', append_to_batch('Alice'))
    print('Call 2:', append_to_batch('Bob'), ' # Bug: Bob should be alone')
    print()
    print('append_to_batch_fixed() called twice:')
    print('Call 1:', append_to_batch_fixed('Alice'))
    print('Call 2:', append_to_batch_fixed('Bob'), ' # Correct: each call gets a fresh list')
    print()
    demonstrate_refcount()


if __name__ == '__main__':
    main()

# Reflection:
# Rebinding a variable name points that label to a different object without changing the
# original object (e.g. `x = [1, 2]; y = x; x = [9, 9]` leaves `y` as `[1, 2]`).
# Mutating an object changes the object in place so every label pointing to it sees the
# change (e.g. `x = [1, 2]; y = x; x.append(3)` makes `y` become `[1, 2, 3]`).
