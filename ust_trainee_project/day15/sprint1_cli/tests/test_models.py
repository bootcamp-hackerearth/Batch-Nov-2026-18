
import pytest

from gradebook.models import TraineeRecord
from gradebook.errors import ScoreRangeError


def test_grade_a():
    record = TraineeRecord("Alice", 92)
    assert record.grade == "A"


def test_grade_b():
    record = TraineeRecord("Charlie", 75)
    assert record.grade == "B"


def test_grade_c():
    record = TraineeRecord("Eva", 63)
    assert record.grade == "C"


def test_grade_f():
    record = TraineeRecord("Bob", 55)
    assert record.grade == "F"


@pytest.mark.parametrize("score", [-1, 101, 150])
def test_invalid_score(score):
    with pytest.raises(ScoreRangeError):
        TraineeRecord("Invalid", score)


def test_tags_are_independent():
    alice = TraineeRecord("Alice", 92)
    bob = TraineeRecord("Bob", 55)

    alice.tags.append("Python")

    assert alice.tags == ["Python"]
    assert bob.tags == []


def test_to_dict():
    record = TraineeRecord("Alice", 92)

    assert record.to_dict() == {
        "name": "Alice",
        "score": 92,
        "grade": "A",
        "tags": []
    }


def test_from_dict():
    data = {
        "name": "Alice",
        "score": 92,
        "grade": "A",
        "tags": ["Python"]
    }

    record = TraineeRecord.from_dict(data)

    assert record.name == "Alice"
    assert record.score == 92
    assert record.grade == "A"
    assert record.tags == ["Python"]
