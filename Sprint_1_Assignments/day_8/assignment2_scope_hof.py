from collections.abc import Callable


def apply(func: Callable[[int], int], values: list[int]) -> list[int]:
    """Apply ``func`` to every value and return the results."""
    return [func(value) for value in values]


def compose(f: Callable[[int], int], g: Callable[[int], int]) -> Callable[[int], int]:
    """Return ``h`` where ``h(x) == f(g(x))``, without using a lambda."""

    def h(x: int) -> int:
        """Apply ``g`` first, then ``f``."""
        return f(g(x))

    return h


def build_pipeline(
    *funcs: Callable[[int], int],
) -> Callable[[int], int]:
    """Chain ``funcs`` left to right, feeding each output into the next."""

    def pipeline(x: int) -> int:
        """Run the value through every function in order."""
        result = x
        for func in funcs:
            result = func(result)
        return result

    return pipeline


OPERATIONS: dict[str, Callable[[int], int]] = {
    "double": lambda n: n * 2,
    "square": lambda n: n * n,
    "negate": lambda n: -n,
    "abs": abs,
}


def run_operation(name: str, value: int) -> int | None:
    """Look up ``name`` in OPERATIONS and call it, or return None."""
    func = OPERATIONS.get(name)
    if func is None:
        return None
    return func(value)


def main() -> None:
    print(
        f"apply(lambda n: n*2, [1, 2, 3, 4]) -> {apply(lambda n: n * 2, [1, 2, 3, 4])}"
    )

    double_then_add1 = compose(lambda n: n + 1, lambda n: n * 2)
    print(f"double_then_add1(5)               -> {double_then_add1(5)}")

    pipe = build_pipeline(lambda n: n * 2, lambda n: n + 10, lambda n: n // 3)
    print(f"pipe(5)                           -> {pipe(5)}")

    print(f"run_operation('double', 7)        -> {run_operation('double', 7)}")
    print(f"run_operation('square', 4)        -> {run_operation('square', 4)}")
    print(f"run_operation('negate', 5)        -> {run_operation('negate', 5)}")
    print(f"run_operation('abs', -5)          -> {run_operation('abs', -5)}")
    print(f"run_operation('unknown', 5)       -> {run_operation('unknown', 5)}")


if __name__ == "__main__":
    main()
