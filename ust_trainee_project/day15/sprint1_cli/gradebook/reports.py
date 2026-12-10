
from gradebook.models import TraineeRecord


PASS_MARK = 60


def list_records(
    records: list[TraineeRecord],
    passing_only: bool = False
) -> list[TraineeRecord]:

    if passing_only:
        records = [
            record for record in records
            if record.score >= PASS_MARK
        ]

    return sorted(
        records,
        key=lambda record: record.score,
        reverse=True
    )


def summarise(records: list[TraineeRecord]) -> dict:
    count = len(records)

    if count == 0:
        return {
            "count": 0,
            "mean": 0.0,
            "min": None,
            "max": None,
            "grades": {}
        }

    scores = [record.score for record in records]

    grade_distribution: dict[str, int] = {}

    for record in records:
        grade_distribution[record.grade] = (
            grade_distribution.get(record.grade, 0) + 1
        )

    return {
        "count": count,
        "mean": sum(scores) / count,
        "min": min(scores),
        "max": max(scores),
        "grades": grade_distribution
    }
