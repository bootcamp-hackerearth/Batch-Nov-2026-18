from dataclasses import dataclass, field

from .errors import ScoreRangeError


@dataclass
class TraineeRecord:
    name: str
    score: int
    tags: list[str] = field(default_factory=list)
    grade: str = field(init=False)

    def __post_init__(self) -> None:
        if not 0 <= self.score <= 100:
            raise ScoreRangeError(self.score)
        self.grade = ("A" if self.score >= 90 else "B" if self.score >= 75
                      else "C" if self.score >= 60 else "F")

    def to_dict(self) -> dict:
        return {"name": self.name, "score": self.score, "tags": list(self.tags)}

    @classmethod
    def from_dict(cls, data: dict) -> "TraineeRecord":
        return cls(data["name"], data["score"], data.get("tags", []))
