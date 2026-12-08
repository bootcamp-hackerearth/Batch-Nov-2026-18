"""Day 12 Assignment 4: Context Managers (__enter__/__exit__ & contextlib)."""

from collections.abc import Iterator
from contextlib import contextmanager, suppress
import time
from types import TracebackType
from typing import Literal


class StopwatchCM:
    """Class-based timing context manager reporting ok/FAILED."""

    def __init__(self, label: str) -> None:
        self.label, self.start, self.elapsed = label, 0.0, 0.0

    def __enter__(self) -> 'StopwatchCM':
        self.start = time.perf_counter()
        return self

    def __exit__(
        self, exc_type: type[BaseException] | None, exc_value: BaseException | None, tb: TracebackType | None
    ) -> Literal[False]:
        self.elapsed = time.perf_counter() - self.start
        print(f"{self.label}: {self.elapsed:.4f}s [{'FAILED' if exc_type else 'ok'}]")
        return False


# `with StopwatchCM('t') as s:` expands to:
#   cm = StopwatchCM('t'); s = cm.__enter__()
#   try: ...body...; cm.__exit__(None, None, None)
#   except BaseException as e:
#       if not cm.__exit__(type(e), e, e.__traceback__): raise


class TransactionCM:
    """Simulates BEGIN / COMMIT / ROLLBACK while propagating failures."""

    def __enter__(self) -> 'TransactionCM':
        print('BEGIN'); return self

    def __exit__(
        self, exc_type: type[BaseException] | None, exc_value: BaseException | None, tb: TracebackType | None
    ) -> Literal[False]:
        print(f'ROLLBACK ({exc_type.__name__})' if exc_type else 'COMMIT')
        return False


@contextmanager
def stopwatch(label: str) -> Iterator[dict[str, float]]:
    """Stretch: @contextmanager timer yielding a mutable dict for caller elapsed lookup."""
    results: dict[str, float] = {}
    t0 = time.perf_counter()
    try:  # Rule: ALWAYS wrap yield in try/finally so teardown still runs on exceptions!
        yield results
    finally:
        results['elapsed'] = time.perf_counter() - t0
        print(f"{label}: {results['elapsed']:.4f}s")


if __name__ == '__main__':
    with StopwatchCM('clean'):
        time.sleep(0.02)
    with TransactionCM():
        pass
    for cm_call in (lambda: StopwatchCM('fail'), lambda: TransactionCM()):
        try:
            with cm_call():
                raise ValueError('demo error')
        except ValueError as e:
            print('Outer caught:', e)

    with stopwatch('gen-ok') as info:
        time.sleep(0.02)
    print('Read elapsed:', round(info['elapsed'], 4))
    try:
        with stopwatch('gen-fail'):
            raise RuntimeError('boom')
    except RuntimeError as e:
        print('Generator caught:', e)

    # Contrast try/except/pass vs honest suppress(KeyError):
    s_old = {'host': 'localhost', 'debug': True}
    for k in ('debug', 'port', 'missing'):
        try: s_old.pop(k)
        except KeyError: pass

    settings = {'host': 'localhost', 'debug': True}
    for k in ('debug', 'port', 'missing'):
        with suppress(KeyError):
            settings.pop(k)
    print('Settings after suppress:', settings)

# Reflection: `contextlib.suppress(FileNotFoundError)` legitimately returns True because ignoring
# missing files is its explicit contract; returning True in `TransactionCM` hides failed writes.
