from collections.abc import Iterator
from contextlib import contextmanager, suppress
import time
from types import TracebackType
from typing import Literal


class StopwatchCM:
    """Class-based context manager timing a block and reporting ok/FAILED."""

    def __init__(self, label: str) -> None:
        self.label = label
        self.start: float = 0.0
        self.elapsed: float = 0.0

    def __enter__(self) -> 'StopwatchCM':
        self.start = time.perf_counter()
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        tb: TracebackType | None,
    ) -> Literal[False]:
        self.elapsed = time.perf_counter() - self.start
        status = 'FAILED' if exc_type is not None else 'ok'
        print(f'{self.label}: {self.elapsed:.4f}s [{status}]')
        return False


# Expansion of `with StopwatchCM('t') as s:`:
#   cm = StopwatchCM('t')
#   s = cm.__enter__()
#   exc = (None, None, None)
#   try:
#       ...body...
#   except BaseException as e:
#       exc = (type(e), e, e.__traceback__)
#       if not cm.__exit__(*exc):
#           raise
#   else:
#       cm.__exit__(None, None, None)


class TransactionCM:
    """Simulates database BEGIN / COMMIT / ROLLBACK while propagating failures."""

    def __enter__(self) -> 'TransactionCM':
        print('BEGIN')
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        tb: TracebackType | None,
    ) -> Literal[False]:
        if exc_type is not None:
            print(f'ROLLBACK ({exc_type.__name__})')
        else:
            print('COMMIT')
        return False


# Stretch: @contextmanager yielding a mutable dict so callers read elapsed timing
@contextmanager
def stopwatch(label: str) -> Iterator[dict[str, float]]:
    """Generator-based timer guaranteeing teardown via try/finally around yield."""
    results: dict[str, float] = {}
    start = time.perf_counter()
    try:
        yield results
    finally:
        elapsed = time.perf_counter() - start
        results['elapsed'] = elapsed
        print(f'{label}: {elapsed:.4f}s')


# Rule learned from deleting `try/finally` around yield:
# Without `try/finally`, an exception inside the `with` block aborts at `yield` and
# SKIPS all teardown code after `yield`. Wrapping `yield` in `try/finally` guarantees cleanup.


def main() -> None:
    with StopwatchCM('clean-work') as sw:
        time.sleep(0.02)
    print('Stored elapsed ->', round(sw.elapsed, 4))

    try:
        with StopwatchCM('failing-work'):
            raise ValueError('bad input')
    except ValueError as e:
        print('Outer caught StopwatchCM error ->', e)

    with TransactionCM():
        print('updating rows...')

    try:
        with TransactionCM():
            raise ValueError('constraint failed')
    except ValueError as e:
        print('Outer caught TransactionCM error ->', e)

    # Generator-based stopwatch (clean + failing)
    with stopwatch('gen-clean') as timing:
        time.sleep(0.02)
    print('Caller read results["elapsed"] ->', round(timing['elapsed'], 4))

    try:
        with stopwatch('gen-fail'):
            raise RuntimeError('boom')
    except RuntimeError as e:
        print('Generator stopwatch still printed teardown before raising ->', e)

    # Contrast: verbose try/except/pass vs honest contextlib.suppress(KeyError)
    settings_old = {'host': 'localhost', 'debug': True}
    for key in ('debug', 'port', 'missing'):
        try:
            settings_old.pop(key)
        except KeyError:
            pass

    settings = {'host': 'localhost', 'debug': True}
    for key in ('debug', 'port', 'missing'):
        with suppress(KeyError):
            settings.pop(key)
    print('Settings after suppress(KeyError) pops ->', settings)


if __name__ == '__main__':
    main()

# Reflection:
# 1. Legitimate suppression (`return True`): `contextlib.suppress(FileNotFoundError)`
#    explicitly promises to ignore only the named exception when an optional cleanup step misses.
# 2. Serious bug (`return True`): returning `True` inside `TransactionCM.__exit__` silently
#    swallows a failed write/constraint error after rollback, fooling the caller into thinking it succeeded.
