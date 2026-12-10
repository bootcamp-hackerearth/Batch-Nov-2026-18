
from dataclasses import dataclass, field

from gradebook.errors import ScoreRangeError


@dataclass
class TraineeRecord:
    name: str
    score: int
    grade: str = field(init=False)
    tags: list[str] = field(default_factory=list)

    def __post_init__(self):
        # Validate score
        if not 0 <= self.score <= 100:
            raise ScoreRangeError(self.score)

        # Calculate grade
        if self.score >= 85:
            self.grade = "A"
        elif self.score >= 70:
            self.grade = "B"
        elif self.score >= 60:
            self.grade = "C"
        else:
            self.grade = "F"

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "score": self.score,
            "grade": self.grade,
            "tags": self.tags
        }

    @classmethod
    def from_dict(cls, data: dict):
        return cls(
            name=data["name"],
            score=data["score"],
            tags=data.get("tags", [])
        )
