"""Assignment 2: Dataclasses + Optional & mypy (Day 14)."""

from dataclasses import dataclass, field
import json
from pathlib import Path
import sys
from typing import Any

DAY13_DIR = Path(__file__).resolve().parent.parent / "day13"
if str(DAY13_DIR) not in sys.path:
    sys.path.insert(0, str(DAY13_DIR))


class ScoreRangeError(ValueError):
    """Raised when a score falls outside the valid 0..100 range."""

    def __init__(self, value: int, message: str | None = None) -> None:
        self.value = value
        super().__init__(message or f"score must be 0-100, got {value}")


@dataclass
class TraineeRecord:
    """Mutable trainee record with generated __init__, __repr__, and __eq__."""

    name: str
    score: int
    tags: list[str] = field(default_factory=list)
    grade: str = field(init=False)

    def __post_init__(self) -> None:
        if not 0 <= self.score <= 100:
            raise ScoreRangeError(self.score)
        if self.score >= 90:
            self.grade = "A"
        elif self.score >= 75:
            self.grade = "B"
        else:
            self.grade = "C"

    def to_dict(self) -> dict[str, Any]:
        """Serialize record fields into a JSON-compatible dictionary."""
        return {
            "name": self.name,
            "score": self.score,
            "tags": list(self.tags),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "TraineeRecord":
        """Reconstruct a TraineeRecord from a dictionary."""
        return cls(
            name=str(data["name"]),
            score=int(data["score"]),
            tags=[str(t) for t in data.get("tags", [])],
        )


@dataclass(order=True)
class Ranked:
    """Comparable ranking entry ordered by score first (then name)."""

    score: int
    name: str


@dataclass(frozen=True)
class Slot:
    """Immutable schedule slot usable as a dictionary key or set element."""

    day: str
    hour: int


def find(roster: list[TraineeRecord], name: str) -> TraineeRecord | None:
    """Return the first matching TraineeRecord by name, or None if not found."""
    for record in roster:
        if record.name == name:
            return record
    return None


def best_by_tag(roster: list[TraineeRecord], tag: str) -> TraineeRecord | None:
    """Return the highest-scoring TraineeRecord carrying `tag`, or None."""
    matching = [record for record in roster if tag in record.tags]
    if not matching:
        return None
    return max(matching, key=lambda item: item.score)


def load_score(raw: str) -> int | str:
    """Return an int score if valid, otherwise a descriptive string message."""
    try:
        return int(raw.strip())
    except ValueError:
        return f"unparseable score: {raw!r}"


def demo_task_1() -> None:
    print("--- Task 1: Dataclasses, Ordering & Frozen Keys ---")
    alice = TraineeRecord("Alice", 92, tags=["capstone", "backend"])
    alice_dup = TraineeRecord("Alice", 92, tags=["capstone", "backend"])
    bob = TraineeRecord("Bob", 55)

    # Free __repr__ and value-based __eq__ (not identity-based)
    print("repr:", alice)
    print("value equality:", alice == alice_dup)
    print("different record:", alice == bob)

    # Note: Writing `tags: list[str] = []` directly in a @dataclass raises
    # `ValueError: mutable default <class 'list'> for field tags is not allowed: use default_factory`
    # at class creation time because sharing one list across instances causes cross-instance bugs.

    ranked_items = [
        Ranked(78, "Charlie"),
        Ranked(92, "Alice"),
        Ranked(64, "Bob"),
    ]
    print("sorted Ranked (ascending):", sorted(ranked_items))

    slot = Slot("Tuesday", 18)
    schedule_map: dict[Slot, str] = {slot: "Evening Gym & Study"}
    print("Slot lookup:", schedule_map[Slot("Tuesday", 18)])

    # Mutating a frozen dataclass raises FrozenInstanceError (a subclass of AttributeError):
    # slot.hour = 19  # -> dataclasses.FrozenInstanceError: cannot assign to field 'hour'


def demo_task_2() -> None:
    print("\n--- Task 2: Optional Narrowing & Genuine Union ---")
    roster = [
        TraineeRecord("Alice", 92, tags=["python", "api"]),
        TraineeRecord("Bob", 76, tags=["python"]),
        TraineeRecord("Charlie", 88, tags=["api", "sql"]),
    ]

    # Deliberate None-blind pattern before narrowing (for mypy demonstration):
    # If you run `mypy` without checking `if found is None:` first, mypy reports:
    # error: Item "None" of "TraineeRecord | None" has no attribute "score" [union-attr]
    #
    # After fixing with narrowing checks and running `mypy day14/assignment2_dataclasses.py`:
    # Success: no issues found in 1 source file

    found = find(roster, "Alice")
    if found is not None:
        print(f"Found {found.name}: score={found.score}, grade={found.grade}")
    else:
        print("Alice not found")

    top_api = best_by_tag(roster, "api")
    if top_api is not None:
        print(f"Top 'api' trainee: {top_api.name} ({top_api.score})")

    for raw_val in ["85", "not-a-number"]:
        parsed = load_score(raw_val)
        if isinstance(parsed, int):
            print("Parsed int score:", parsed + 5)
        else:
            # Use exceptions (like ScoreRangeError / ValueError) when invalid input is an
            # exceptional failure; use `int | str` unions when both branches are normal values
            # (for example, returning a parsed number or a status/label string).
            print("Non-int result:", parsed)


def demo_stretch() -> None:
    print("\n--- Stretch: JSON Round-Trip ---")
    original = TraineeRecord("Dana", 84, tags=["pytest", "mypy"])
    encoded = json.dumps(original.to_dict())
    decoded = TraineeRecord.from_dict(json.loads(encoded))
    assert decoded == original
    print("Round-trip succeeded:", decoded)


# Reflection:
# Hand-writing __init__, __repr__, and __eq__ first showed what those methods actually do
# under the hood instead of treating @dataclass as black-box magic. That made it obvious why
# default_factory is needed for mutable fields and when a hand-written class still beats a
# dataclass. Moving to @dataclass afterwards speeds up data modeling while keeping full mental clarity.


if __name__ == "__main__":
    demo_task_1()
    demo_task_2()
    demo_stretch()