"""Day 9 Assignment 4: Type Hints Everywhere."""

from typing import Any

RAW = [' alice :92', 'BOB:55', 'charlie:78 ', 'diana:92', 'eve:45']


def average(scores: list[int]) -> float:
    return sum(scores) / len(scores)  # -> float: '/' always returns float


def tally(grades: list[str]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for g in grades:
        counts[g] = counts.get(g, 0) + 1
    return counts  # -> dict[str, int]: grade label mapped to count


def parse(raw: str) -> tuple[str, int]:
    name, score = raw.split(':')
    return name.strip().title(), int(score)  # -> tuple[str, int]: fixed (name, score) pair


def unique_cities(trainees: list[dict[str, Any]]) -> set[str]:
    return {str(t['city']) for t in trainees}  # -> set[str]: distinct city names


def log(message: str) -> None:
    print(f'[LOG] {message}')  # -> None: side-effect output only


def from_rows(rows: list[str]) -> list[tuple[str, int]]:
    return [parse(r) for r in rows]


def summarise(records: list[tuple[str, int]]) -> dict[str, float]:
    scores = [s for _, s in records]
    return {'count': float(len(scores)), 'mean': sum(scores) / len(scores), 'best': float(max(scores))}


if __name__ == '__main__':
    log(f"avg={average([92, 55, 78])}, tally={tally(['A', 'B', 'A'])}")
    log(f"cities={sorted(unique_cities([{'city': 'Kochi'}, {'city': 'Chennai'}, {'city': 'Kochi'}]))}")
    print('summarise:', summarise(from_rows(RAW)))

    # Editor/mypy BEFORE run: Argument 1 to "summarise" has incompatible type "str"; expected "list[tuple[str, int]]" [arg-type]
    # Runtime WITHOUT type enforcement: crashes unpacking 'o' into 2 vars (ValueError)
    # Stretch mypy output on line 51 (without # type: ignore):
    # assignment4_typehints.py:51: error: Argument 1 to "summarise" has incompatible type "str"; expected "list[tuple[str, int]]"  [arg-type]
    try:
        summarise('oops')  # type: ignore[arg-type]
    except ValueError as e:
        print('Runtime oops:', type(e).__name__, e)

# Reflection: Parameter hints catch passing raw strings (`summarise('oops')`) in editor/mypy before
# execution, and return hints (`-> None`, `-> dict[str, float]`) prevent misusing return values.
