from dataclasses import dataclass, field
import json
from typing import Any

from errors import ScoreRangeError
from gradebook import grade as letter_grade


@dataclass
class TraineeRecord:
    name: str
    score: int
    tags: list[str] = field(default_factory=list)
    grade: str = field(init=False)

    def __post_init__(self) -> None:
        if not 0 <= self.score <= 100:
            raise ScoreRangeError(self.score)
        self.grade = letter_grade(self.score)

    def to_dict(self) -> dict[str, Any]:
        return {'name': self.name, 'score': self.score, 'tags': list(self.tags)}

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> 'TraineeRecord':
        return cls(d['name'], d['score'], list(d.get('tags', [])))


@dataclass(order=True)
class Ranked:
    score: int
    name: str


@dataclass(frozen=True)
class Slot:
    day: str
    hour: int


def find(roster: list[TraineeRecord], name: str) -> TraineeRecord | None:
    return next((t for t in roster if t.name == name), None)


def best_by_tag(roster: list[TraineeRecord], tag: str) -> TraineeRecord | None:
    hits = [t for t in roster if tag in t.tags]
    return max(hits, key=lambda t: t.score) if hits else None


def load_score(raw: str) -> int | str:
    try:
        return int(raw)
    except ValueError:
        return f'unparseable: {raw!r}'


def caller_demo(roster: list[TraineeRecord]) -> None:
    # Without None checks, mypy reported:
    #   error: Item "None" of "TraineeRecord | None" has no attribute "score"  [union-attr]
    #   error: Item "None" of "TraineeRecord | None" has no attribute "name"  [union-attr]
    found = find(roster, 'Alice')
    if found is not None:
        print('found:', found.name, found.score)

    tagged = best_by_tag(roster, 'python')
    if tagged is not None:
        print('best:', tagged.name, tagged.score)

    for raw in ('92', 'bad'):
        val = load_score(raw)
        print('int:' if isinstance(val, int) else 'err:', val)
    # Day 12 custom exceptions are better than `int | str` when callers need to fail fast.

# After adding None checks, mypy reported: Success: no issues found in 1 source file


if __name__ == '__main__':
    alice = TraineeRecord('Alice', 92, ['python'])
    bob = TraineeRecord('Bob', 55, ['python'])
    print(alice)
    print('eq:', alice == TraineeRecord('Alice', 92, ['python']))
    print('sorted:', sorted([Ranked(78, 'Charlie'), Ranked(92, 'Alice')]))

    slot = Slot('Mon', 9)
    print('slot:', {slot: 'Lab'}[slot])
    # slot.hour = 10 -> FrozenInstanceError: cannot assign to field 'hour'

    caller_demo([alice, bob])

    rebuilt = TraineeRecord.from_dict(json.loads(json.dumps(alice.to_dict())))
    assert rebuilt == alice
    print('round-trip ok:', rebuilt)


# Reflection:
# Writing __init__, __repr__, and __eq__ by hand on Days 10-11 taught us how
# Python builds, prints, and compares objects. Because we already understand that
# machinery, @dataclass feels like a clean shortcut instead of black magic. It
# also makes it obvious when to add __post_init__ or use a plain class instead.
