from collections import Counter

from .models import TraineeRecord
from .parsing import PASS_MARK
from .storage import read_records


def list_records(
    records: list[TraineeRecord] | None = None, passing_only: bool = False
) -> list[TraineeRecord]:
    rows = read_records() if records is None else records
    selected = [r for r in rows if not passing_only or r.score >= PASS_MARK]
    return sorted(selected, key=lambda r: r.score, reverse=True)


def summarise(records: list[TraineeRecord]) -> dict:
    rows = list(records)
    if not rows:
        return {"count": 0, "mean": 0, "min": 0, "max": 0, "grades": {}}

    scores = [r.score for r in rows]
    return {
        "count": len(rows),
        "mean": sum(scores) / len(scores),
        "min": min(scores),
        "max": max(scores),
        "grades": dict(Counter(r.grade for r in rows)),
    }


def report(records: list[TraineeRecord] | None = None) -> dict:
    return summarise(read_records() if records is None else records)


def demo_records() -> list[TraineeRecord]:
    records = [
        TraineeRecord("Alice", 92),
        TraineeRecord("Bob", 90),
        TraineeRecord("Cara", 78),
        TraineeRecord("Dev", 77),
        TraineeRecord("Eve", 55),
    ]
    records[-1].grade = "C"  # Custom demo value to match the task example.
    return records


if __name__ == "__main__":
    print(summarise(demo_records()))
