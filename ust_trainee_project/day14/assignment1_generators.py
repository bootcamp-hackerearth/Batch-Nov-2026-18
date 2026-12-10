from collections.abc import Iterator, Iterable
from contextlib import contextmanager
from pathlib import Path
import sys
import tempfile
import time

# Ensure day13 gradebook is importable when running the script directly
DAY13_DIR = Path(__file__).resolve().parent.parent / "day13"
if str(DAY13_DIR) not in sys.path:
    sys.path.insert(0, str(DAY13_DIR))

from gradebook.parsing import parse_line  # noqa: E402


class Roster:
    """Iterable roster that hands out a fresh iterator on each __iter__ call."""

    def __init__(self, members: Iterable[str]) -> None:
        self._members: list[str] = list(members)

    def __iter__(self) -> Iterator[str]:
        # Delegates to the list's iterator; each loop/list()/unpacking gets a fresh cursor.
        return iter(self._members)


def read_lines(path: Path, counter: list[int] | None = None) -> Iterator[str]:
    """Lazily yield stripped, non-empty lines from `path`."""
    with path.open("r", encoding="utf-8") as handle:
        for raw_line in handle:
            if counter is not None:
                counter[0] += 1
            cleaned = raw_line.strip()
            if cleaned:
                yield cleaned


def parse(lines: Iterable[str]) -> Iterator[tuple[str, int]]:
    """Lazily yield (name, score) tuples using gradebook.parsing.parse_line."""
    for line in lines:
        yield parse_line(line)


def top_scorers(records: Iterable[tuple[str, int]], mark: int = 75) -> Iterator[tuple[str, int]]:
    """Lazily filter records at or above `mark` using a generator expression."""
    return (record for record in records if record[1] >= mark)


def flatten(*iterables: Iterable[int]) -> Iterator[int]:
    """Lazily yield elements across multiple iterables using `yield from`."""
    for iterable in iterables:
        yield from iterable


@contextmanager
def stopwatch(label: str) -> Iterator[None]:
    """Context manager built on a generator demonstrating pause/resume phases."""
    # [before-yield] Setup runs up to `yield` when entering the `with` block.
    start = time.perf_counter()
    try:
        yield
        # [paused] Execution is suspended here while the body inside `with` runs.
    finally:
        # [after-yield] Resumes after `yield` (including on exceptions) for teardown.
        elapsed_ms = (time.perf_counter() - start) * 1000
        print(f"[stopwatch:{label}] {elapsed_ms:.3f} ms")


def demo_task_1() -> None:
    print("--- Task 1: Protocol by Hand & Iterable Class ---")
    scores = [92, 55, 78]
    it = iter(scores)

    # A `for` loop calls `iter()` once, calls `next()` repeatedly, and catches
    # `StopIteration` automatically to end the loop cleanly.
    try:
        while True:
            value = next(it)
            print("manual next():", value)
    except StopIteration:
        print("caught StopIteration")

    # Exhaustion check: an iterator is a one-shot cursor, so a second list() is empty.
    # The underlying `scores` list survives because calling `iter(scores)` creates a new cursor.
    fresh_it = iter(scores)
    print("first list(it):", list(fresh_it))
    print("second list(it):", list(fresh_it))

    roster = Roster(["Alice", "Bob", "Charlie", "Dana"])
    print("for over Roster:")
    for member in roster:
        print(" ", member)

    print("list(roster):", list(roster))
    first, second, *remaining = roster
    print("unpacked roster:", first, second, remaining)


def demo_task_2() -> None:
    print("\n--- Task 2: Lazy Pipeline & yield from ---")
    lines_read = [0]

    with tempfile.TemporaryDirectory() as tmp_dir:
        sample_file = Path(tmp_dir) / "scores_1000.txt"
        generated_lines = [
            f"student_{i}:{(i * 7 + 50) % 101}" for i in range(1, 1001)
        ]
        sample_file.write_text("\n".join(generated_lines) + "\n", encoding="utf-8")

        pipeline = top_scorers(parse(read_lines(sample_file, counter=lines_read)), mark=75)

        first_five: list[tuple[str, int]] = []
        for record in pipeline:
            first_five.append(record)
            if len(first_five) == 5:
                break

        print("first 5 scorers:", first_five)
        print(f"lines read before 5 results: {lines_read[0]} (out of 1000)")

    flattened = list(flatten([10, 20], [30, 40], [50, 60]))
    print("flattened lists:", flattened)


def demo_stretch() -> None:
    print("\n--- Stretch: Generator @contextmanager Stopwatch ---")
    with stopwatch("sum_range"):
        total = sum(range(100_000))
    print("computed total:", total)


# Reflection:
# Reading only 9 lines out of 1,000 to get 5 matching records is critical in production
# when processing multi-gigabyte log/export files or paginated APIs under strict memory or
# latency budgets. Materializing an entire dataset into memory upfront risks out-of-memory
# crashes or slow responses when a caller only needs the first few matching items or stops early.


if __name__ == "__main__":
    demo_task_1()
    demo_task_2()
    demo_stretch()