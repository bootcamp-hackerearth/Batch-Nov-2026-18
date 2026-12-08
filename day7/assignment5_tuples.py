"""Day 7 Assignment 5: Tuples, Extended Unpacking, and NamedTuples."""

from typing import NamedTuple


class TraineeResult(NamedTuple):
    """Immutable lightweight record for a graded trainee."""

    name: str
    score: int
    grade: str
    status: str


def parse_record(raw: str) -> tuple[str, int]:
    """Parse 'Name:Score' into a (Name, int) tuple; raise ValueError on invalid format."""
    if ':' not in raw:
        raise ValueError(f'expected Name:Score format, got {raw!r}')
    name, score_text = raw.split(':', maxsplit=1)
    clean_name = name.strip().title()
    if not clean_name:
        raise ValueError(f'missing name in record: {raw!r}')
    return clean_name, int(score_text.strip())


def classify(name: str, score: int) -> TraineeResult:
    """Create a TraineeResult named tuple with computed grade and PASS/FAIL status."""
    if score >= 90:
        grade = 'A'
    elif score >= 80:
        grade = 'B'
    elif score >= 70:
        grade = 'C'
    elif score >= 60:
        grade = 'D'
    else:
        grade = 'F'
    status = 'PASS' if score >= 60 else 'FAIL'
    return TraineeResult(name=name, score=score, grade=grade, status=status)


def from_pairs(pairs: list[tuple[str, int]]) -> list[TraineeResult]:
    """Convert a list of (name, score) pairs into TraineeResult records."""
    return [classify(name, score) for name, score in pairs]


def main() -> None:
    """Run all Day 7 Assignment 5 demonstrations."""
    raw_rows = ['alice:92', 'bob:55', 'charlie:78']
    pairs = [parse_record(row) for row in raw_rows]
    print('Parsed pairs ->', pairs)

    results = from_pairs(pairs)
    for item in results:
        print(f'  {item.name:<10} score={item.score} grade={item.grade} [{item.status}]')

    # Stretch: * extended unpacking in a single assignment
    scores = [92, 55, 78, 88, 96, 45, 67]
    first, *middle, last = scores
    print(f'Stretch unpack -> first={first}, middle={middle}, last={last}')


if __name__ == '__main__':
    main()

# Reflection:
# 1. Semantic contract: returning a tuple communicates a fixed-structure record whose fields
#    should not be appended to, removed from, or reordered, whereas a list signals a mutable sequence.
# 2. Hashability & safety: because tuples are immutable, callers cannot accidentally mutate the
#    returned values in place, and the tuple can safely serve as a dict key or set member.
