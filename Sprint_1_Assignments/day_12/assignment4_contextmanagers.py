import time
from contextlib import contextmanager, suppress


@contextmanager
def stopwatch(label: str):
    start = time.perf_counter()
    try:
        yield
    finally:
        print(f"{label}: {time.perf_counter() - start:.4f}s")


# Broken variant: the teardown sits after yield instead of in finally.
@contextmanager
def stopwatch_no_teardown(label: str):
    start = time.perf_counter()
    yield
    print(f"{label}: {time.perf_counter() - start:.4f}s")


# Rule: code after yield runs only on a clean exit. Any teardown that must
# run when the block raises belongs in finally around the yield.


class StopwatchCM:
    def __init__(self, label: str) -> None:
        self.label = label
        self.elapsed = 0.0

    def __enter__(self) -> "StopwatchCM":
        self._start = time.perf_counter()
        return self

    def __exit__(self, exc_type, exc, tb) -> bool:
        self.elapsed = time.perf_counter() - self._start
        status = "ok" if exc_type is None else "FAILED"
        print(f"{self.label}: {self.elapsed:.4f}s [{status}]")
        return False


class TransactionCM:
    def __enter__(self) -> "TransactionCM":
        print("BEGIN")
        return self

    def __exit__(self, exc_type, exc, tb) -> bool:
        if exc_type is None:
            print("COMMIT")
        else:
            print(f"ROLLBACK ({exc_type.__name__})")
        return False


def main() -> None:
    with StopwatchCM("clean") as s:
        time.sleep(0.1)
    print(f"elapsed -> {s.elapsed:.4f}s")

    try:
        with StopwatchCM("boom") as s2:
            raise RuntimeError("kaboom")
    except RuntimeError as e:
        print(f"propagated: {e}")
    print(f"failed elapsed -> {s2.elapsed:.4f}s")

    print()
    with TransactionCM():
        print("do_updates()")

    try:
        with TransactionCM():
            raise ValueError("bad update")
    except ValueError as e:
        print(f"still raised: {e}")

    print()
    with stopwatch("clean"):
        time.sleep(0.05)
    try:
        with stopwatch("boom"):
            raise ValueError("kaboom")
    except ValueError:
        print("boom: teardown printed, then the error propagated")

    print()
    with stopwatch_no_teardown("clean2"):
        time.sleep(0.01)
    try:
        with stopwatch_no_teardown("broken"):
            raise ValueError("kaboom")
    except ValueError:
        print("broken: teardown line skipped on error")

    print()
    settings = {"a": 1, "b": 2, "c": 3}
    for key in ("a", "x", "b"):
        try:
            settings.pop(key)
        except KeyError:
            pass
    print(f"try/except/pass -> {settings}")

    settings = {"a": 1, "b": 2, "c": 3}
    for key in ("a", "x", "b"):
        with suppress(KeyError):
            settings.pop(key)
    print(f"suppress        -> {settings}")


# with StopwatchCM("t") as s: body() desugars to:
# cm = StopwatchCM("t")
# s = cm.__enter__()
# try:
#     body()
# except BaseException as exc:
#     if not cm.__exit__(type(exc), exc, exc.__traceback__):
#         raise
# else:
#     cm.__exit__(None, None, None)


if __name__ == "__main__":
    main()
