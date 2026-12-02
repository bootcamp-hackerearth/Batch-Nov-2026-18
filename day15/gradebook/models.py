from dataclasses import dataclass, field
from typing import Any
from gradebook.errors import RecordFormatError, ScoreRangeError
PASS_MARK = 60
def grade(score: int) -> str:
    if not 0 <= score <= 100:
        raise ScoreRangeError(score)
    if score >= 90:
        return 'A'
    if score >= 80:
        return 'B'
    if score >= 70:
        return 'C'
    return 'D' if score >= PASS_MARK else 'F'
@dataclass
class TraineeRecord:
    name: str
    score: int
    tags: list[str] = field(default_factory=list)
    grade: str = field(init=False)
    def __post_init__(self) -> None:
        self.name = self.name.strip()
        if not self.name:
            raise RecordFormatError('empty name')
        if not 0 <= self.score <= 100:
            raise ScoreRangeError(self.score)
        self.grade = grade(self.score)
    def __str__(self) -> str:
        return f'{self.name}: {self.score} ({self.grade})'

    def to_dict(self) -> dict[str, Any]:
        return {'name': self.name, 'score': self.score, 'tags': list(self.tags)}
    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> 'TraineeRecord':
        return cls(data['name'], data['score'], list(data.get('tags', [])))
