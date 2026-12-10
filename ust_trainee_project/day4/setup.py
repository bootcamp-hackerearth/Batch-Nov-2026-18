import sys
import pip


def print_environment_info() -> None:
    """Print Python version, pip version, and virtual environment status."""
    py_ver = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
    print(f"Python: {py_ver}")
    print(f"pip: {pip.__version__}")
    is_venv = sys.prefix != sys.base_prefix
    status = "virtual environment active" if is_venv else "virtual environment inactive"
    print(f"Environment: {status}")


def demonstrate_labels() -> None:
    """Demonstrate that Python variables are labels pointing to objects."""
    a = [1, 2, 3]
    b = a  # Both 'a' and 'b' point to the exact same list object in memory
    print(f"id(a) == id(b): {id(a) == id(b)}")
    a[0] = 99  # Mutates the shared list object in place
    print("After modifying through 'a':")
    print(f"a = {a}")
    print(f"b = {b}")


def append_to_batch(name: str, batch: list[str] = []) -> list[str]:
    """Demonstrate the mutable default argument trap (buggy version)."""
    batch.append(name)
    return batch


def append_to_batch_fixed(name: str, batch: list[str] | None = None) -> list[str]:
    """Append a trainee name to a batch list safely using None sentinel."""
    if batch is None:
        batch = []
    batch.append(name)
    return batch


if __name__ == "__main__":
    print_environment_info()
    demonstrate_labels()
    print("Call 1:", append_to_batch("Alice"))
    print("Call 2:", append_to_batch("Bob"))
    print("Call 1:", append_to_batch_fixed("Alice"))
    print("Call 2:", append_to_batch_fixed("Bob"))