from collections import Counter
from typing import Any

from gradebook.models import PASS_MARK, TraineeRecord, grade


def list_records(records: list[TraineeRecord], passing_only: bool = False) -> list[TraineeRecord]:
    items = [r for r in records if not passing_only or r.score >= PASS_MARK]
    return sorted(items, key=lambda r: r.score, reverse=True)


def summarise(records: list[TraineeRecord]) -> dict[str, Any]:
    if not records:
        return {'count': 0, 'mean': 0.0, 'min': 0, 'max': 0, 'grades': {}}
    scores = [r.score for r in records]
    return {
        'count': len(records),
        'mean': round(sum(scores) / len(records), 1),
        'min': min(scores),
        'max': max(scores),
        'grades': dict(sorted(Counter(r.grade for r in records).items())),
    }


__all__ = ['PASS_MARK', 'grade', 'list_records', 'summarise']
