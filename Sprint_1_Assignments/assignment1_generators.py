from collections.abc import Iterable, Iterator
from itertools import islice
from pathlib import Path

from gradebook.parsing import parse_line


def drive_by_hand(items: list[int]) -> None:
    it: Iterator[int] = iter(items)

    while True:
        try:
            value = next(it)
        except StopIteration:
            # A for loop calls iter() once, calls next() on every pass, and
            # swallows StopIteration to end the loop quietly. That is why for
            # never crashes on the last item, and why the exception only
            # reaches us when we drive next() by hand.
            print("next(it) --> StopIteration (caught)")
            break

        print(f"next(it) --> {value}")


def show_exhaustion(names: list[str]) -> None:
    it: Iterator[str] = iter(names)

    first = list(it)
    second = list(it)

    print(f"list(it) --> {first} then {second}")

    # The list is the data; the iterator is only a cursor remembering how far
    # along it is. list(it) drains that cursor, but removes nothing from names.
    # A fresh iter(names) starts over, so the data is still fully reachable.
    print(f"list(names) --> {list(names)}  (the source list is untouched)")


class Roster:
    def __init__(self, members: Iterable[str]) -> None:
        self._members: list[str] = list(members)

    def __iter__(self) -> Iterator[str]:
        return iter(self._members)


def prove_iterable(roster: Roster) -> None:
    looped: list[str] = []
    for member in roster:
        looped.append(member)
    print(f"for  --> {looped}")

    print(f"list --> {list(roster)}")

    first, second, third = roster
    print(f"unpack --> first={first!r}, second={second!r}, third={third!r}")

    print(f"again --> {list(roster)}  (second pass, still complete)")

    assert looped == list(roster) == ["Alice", "Bob", "Cara"]
    assert (first, second, third) == ("Alice", "Bob", "Cara")
    assert isinstance(roster, Iterable)
    print("assertions passed: Roster is a reusable iterable")


_lines_read = 0


def read_lines(path: Path) -> Iterator[str]:
    global _lines_read

    with open(path, encoding="utf-8") as handle:
        for raw in handle:
            _lines_read += 1
            line = raw.strip()
            if line:
                yield line


def parse(lines: Iterable[str]) -> Iterator[tuple[str, int]]:
    for line in lines:
        record = parse_line(line)
        yield record.name, record.score


def top_scorers(records: Iterable[tuple[str, int]], mark: int = 75) -> Iterator[tuple[str, int]]:
    return (record for record in records if record[1] >= mark)


def flatten(*iterables: Iterable) -> Iterator:
    for iterable in iterables:
        yield from iterable


def write_demo_file(path: Path, total: int = 1000) -> None:
    scores = [88, 42, 91, 67, 79, 55]

    with open(path, "w", encoding="utf-8") as handle:
        for number in range(1, total + 1):
            if number % 10 == 0:
                handle.write("\n")
                continue
            handle.write(f"Student{number:04d}:{scores[(number - 1) % len(scores)]}\n")


def demo_pipeline(total: int = 1000) -> None:
    global _lines_read

    path = Path(__file__).resolve().parent / "data" / "demo_scores.txt"
    path.parent.mkdir(exist_ok=True)
    write_demo_file(path, total)

    _lines_read = 0
    records = parse(read_lines(path))

    for name, score in islice(top_scorers(records), 5):
        print(f"  {name}: {score}")

    print(f"Lines read before 5 results: {_lines_read}  (not {total})")


def demo_flatten() -> None:
    first = [1, 2, 3]
    second = ["a", "b"]
    third = (True, False)

    print(f"flatten --> {list(flatten(first, second, third))}")


def main() -> None:
    print("--- 1. iter()/next() by hand ---")
    drive_by_hand([92, 55, 78])

    print("\n--- 2. exhaustion of a single iterator ---")
    show_exhaustion(["Alice", "Bob", "Cara"])

    print("\n--- 3. Roster: an iterable we own ---")
    prove_iterable(Roster(["Alice", "Bob", "Cara"]))

    print("\n--- 4. lazy pipeline over 1,000 lines ---")
    demo_pipeline()

    print("\n--- 5. flatten with yield from ---")
    demo_flatten()


if __name__ == "__main__":
    main()
