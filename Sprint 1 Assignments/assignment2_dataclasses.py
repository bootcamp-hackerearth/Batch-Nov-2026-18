"""Assignment 2: dataclasses, Optional honesty, and mypy."""

from dataclasses import dataclass

from gradebook import ScoreRangeError, TraineeRecord


@dataclass(order=True)
class Ranked:
    score: int
    name: str


@dataclass(frozen=True)
class Slot:
    day: str
    hour: int


def find(roster: list[TraineeRecord], name: str) -> TraineeRecord | None:
    return next((r for r in roster if r.name == name), None)


def best_by_tag(roster: list[TraineeRecord], tag: str) -> TraineeRecord | None:
    return max((r for r in roster if tag in r.tags), key=lambda r: r.score, default=None)


def load_score(raw: str) -> int | str:
    return int(raw) if raw.isdigit() and 0 <= int(raw) <= 100 else f"not a score: {raw!r}"


print(f"TraineeRecord('Alice', 92) -> {TraineeRecord('Alice', 92)!r}")
print(f"value == --> {TraineeRecord('Alice', 92) == TraineeRecord('Alice', 92)}")

roster = [TraineeRecord("Alice", 92, ["python"]), TraineeRecord("Bob", 55),
          TraineeRecord("Cara", 78, ["python", "sql"]), TraineeRecord("Dev", 60)]
print(*sorted(Ranked(r.score, r.name) for r in roster), sep="\n")

print("dict key -->", {Slot("Mon", 9): "Alice"}[Slot("Mon", 9)])
# Slot("Mon", 9).hour = 10  # FrozenInstanceError: cannot assign to field 'hour'

try:
    TraineeRecord("Mia", 120)
except ScoreRangeError as e:
    print(f"ScoreRangeError (caught): {e}")

# Without None checks mypy reports:
#   print(found.score) -> Item "None" of "TraineeRecord | None" has no attribute "score"  [union-attr]
#   print(best_by_tag(roster, "python").name) -> Item "None" of "TraineeRecord | None" has no attribute "name"  [union-attr]
found = find(roster, "Alice")
if found is not None: print(f"find -> {found.name}: {found.score}")
best = best_by_tag(roster, "python")
if best is not None: print(f"best_by_tag -> {best.name}: {best.score}")

for raw in ("92", "n/a"):
    value = load_score(raw)
    print(f"{raw} -> int {value}" if isinstance(value, int) else f"{raw} -> str {value!r}")

# Unions suit expected, recoverable failures. If a bad score is a bug, Day 12
# exceptions are better: ScoreRangeError can't be ignored, success stays int.
# $ python -m mypy assignment2_dataclasses.py
# Success: no issues found in 1 source file
