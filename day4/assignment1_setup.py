"""Day 4 Assignment 1: Setup & Object Model."""

import pip
import sys


def print_environment_info() -> None:
    """Print Python version, pip version, and venv status."""
    py = f'{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}'
    env = 'virtual environment active' if sys.prefix != sys.base_prefix else 'system Python'
    print(f'Python: {py}\npip: {pip.__version__}\nEnvironment: {env}')


def demonstrate_labels() -> None:
    """Show two variables sharing one list object via labels."""
    a = [1, 2, 3]
    b = a  # Both labels point to the same list in memory
    print('id(a) == id(b):', id(a) == id(b))
    a[0] = 99  # Mutates the shared list in place
    print(f"After modifying 'a': a = {a}, b = {b}  # b also changed")


def append_to_batch(name: str, batch: list[str] = []) -> list[str]:
    """Append name to a mutable default list (buggy on repeat calls).

    Args:
        name: Trainee name.
        batch: Shared default list created once at definition time.
    Returns:
        The shared batch list.
    """
    batch.append(name)
    return batch


def append_to_batch_fixed(name: str, batch: list[str] | None = None) -> list[str]:
    """Append name safely using None sentinel for a fresh list per call.

    Args:
        name: Trainee name.
        batch: Existing list, or None to create a new one.
    Returns:
        The updated batch list.
    """
    if batch is None:
        batch = []
    batch.append(name)
    return batch


def demonstrate_refcount() -> None:
    """Stretch: show reference counts changing as a name is deleted."""
    items = [10, 20, 30]
    alias = items
    print('Refcount with alias:', sys.getrefcount(items))
    del alias
    print('Refcount after del alias:', sys.getrefcount(items))


if __name__ == '__main__':
    print_environment_info()
    demonstrate_labels()
    print('Buggy Call 1:', append_to_batch('Alice'))
    print('Buggy Call 2:', append_to_batch('Bob'))
    print('Fixed Call 1:', append_to_batch_fixed('Alice'))
    print('Fixed Call 2:', append_to_batch_fixed('Bob'))
    demonstrate_refcount()

# Reflection: Rebinding points a name to a new object (x = [1]; y = x; x = [9] keeps y as [1]).
# Mutating edits the existing object in place (x = [1]; y = x; x.append(2) changes y to [1, 2]).
