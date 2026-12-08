"""Day 7 Assignment 5: Tuples, NamedTuples & Extended Unpacking."""

from typing import NamedTuple


class TraineeResult(NamedTuple):
    """Immutable lightweight record for one trainee result."""

    name: str
    score: int
    grade: str
    status: str


def parse_record(raw: str) -> tuple[str, int]:
    """Parse 'Name:Score' into (Title Name, int score); raise ValueError if malformed."""
    if ':' not in raw:
        raise ValueError(f'Expected Name:Score, got {raw!r}')
    name, score = raw.split(':', maxsplit=1)
    if not name.strip():
        raise ValueError('Missing trainee name')
    return name.strip().title(), int(score.strip())


def classify(name: str, score: int) -> TraineeResult:
    """Build a TraineeResult named tuple with letter grade and PASS/FAIL status."""
    grade = 'A' if score >= 90 else 'B' if score >= 80 else 'C' if score >= 70 else 'D' if score >= 60 else 'F'
    return TraineeResult(name, score, grade, 'PASS' if score >= 60 else 'FAIL')


def from_pairs(pairs: list[tuple[str, int]]) -> list[TraineeResult]:
    """Convert (name, score) pairs into TraineeResult records."""
    return [classify(n, s) for n, s in pairs]


if __name__ == '__main__':
    pairs = [parse_record(r) for r in ['alice:92', 'bob:55', 'charlie:78']]
    for item in from_pairs(pairs):
        print(f'{item.name:<10} score={item.score} grade={item.grade} [{item.status}]')

    # Stretch: * extended unpacking in one assignment
    first, *middle, last = [92, 55, 78, 88, 96, 45, 67]
    print(f'Unpacked -> first={first}, middle={middle}, last={last}')

# Reflection: Returning a tuple signals a fixed immutable record (callers cannot accidentally
# mutate or resize it) and allows the result to be hashed for dict keys or sets.
