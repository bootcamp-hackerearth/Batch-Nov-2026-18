from collections.abc import Iterable, Iterator
from contextlib import contextmanager
from pathlib import Path
import time

from gradebook import parse_line


class Roster:
    def __init__(self, members: list[str]) -> None:
        self._members = members

    def __iter__(self) -> Iterator[str]:
        return iter(self._members)


def task1_iterators() -> None:
    scores = [92, 55, 78]
    it = iter(scores)
    while True:
        try:
            print(next(it))
        except StopIteration:
            print('next(it) --> StopIteration (caught)')
            break
    # `for` calls iter() once, then next() repeatedly until StopIteration.

    it2 = iter(scores)
    print('list(it) -->', list(it2), 'then', list(it2))
    # `scores` survives because a list is an iterable (makes fresh iterators);
    # `it2` is a one-shot cursor that can only move forward once.

    roster = Roster(['Alice', 'Bob', 'Charlie'])
    for name in roster:
        print('for:', name)
    a, b, c = roster
    print('list & unpack:', list(roster), (a, b, c))


def read_lines(path: Path, count: list[int]) -> Iterator[str]:
    """Yield stripped non-empty lines lazily."""
    with path.open() as f:
        for line in f:
            count[0] += 1
            text = line.strip()
            if text:
                yield text


def parse(lines: Iterable[str]) -> Iterator[tuple[str, int]]:
    """Parse each line lazily."""
    for line in lines:
        yield parse_line(line)


def top_scorers(records: Iterable[tuple[str, int]], mark: int = 75) -> Iterator[tuple[str, int]]:
    """Generator expression filtering records by mark."""
    return (r for r in records if r[1] >= mark)


def flatten(*iterables: Iterable[int]) -> Iterator[int]:
    """Flatten one level lazily with yield from."""
    for group in iterables:
        yield from group


@contextmanager
def stopwatch(label: str) -> Iterator[None]:
    """Stretch: @contextmanager stopwatch with generator phases."""
    start = time.perf_counter()            # before-yield (__enter__)
    try:
        yield                              # paused (caller's with-block)
    finally:
        ms = (time.perf_counter() - start) * 1000  # after-yield (__exit__)
        print(f'{label}: {ms:.2f}ms')              # after-yield


if __name__ == '__main__':
    task1_iterators()

    data_dir = Path(__file__).parent / 'data'
    data_dir.mkdir(exist_ok=True)
    big_file = data_dir / 'big_scores.txt'
    big_file.write_text('\n'.join(f't{i}:{90 if i % 2 == 0 else 50}' for i in range(1000)) + '\n')

    lines_read = [0]
    with stopwatch('pipeline'):
        top5: list[tuple[str, int]] = []
        for rec in top_scorers(parse(read_lines(big_file, lines_read))):
            top5.append(rec)
            if len(top5) == 5:
                break

    print('top 5:', top5)
    print(f'lines read before 5 results: {lines_read[0]} (not 1000)')
    print('flatten:', list(flatten([1, 2], [3, 4], [5])))


# Reflection:
# When scanning a multi-GB log file or paginated API for the first 5 matches,
# loading everything into memory can crash the app. Generators stream one item
# at a time and stop early as soon as enough results are found.
