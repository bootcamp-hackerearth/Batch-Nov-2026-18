import pytest

from gradebook.errors import ScoreRangeError
from gradebook.grading import grade
from gradebook.models import TraineeRecord


@pytest.mark.parametrize(
    ("score", "letter"),
    [
        (100, "A"),
        (90, "A"),
        (89, "B"),
        (75, "B"),
        (74, "C"),
        (60, "C"),
        (59, "F"),
        (0, "F"),
    ],
)
def test_grade_boundaries(score, letter):
    assert grade(score) == letter
    assert TraineeRecord("Trainee", score).grade == letter


@pytest.mark.parametrize("score", [-1, 101])
def test_score_range_error_carries_payload(score):
    with pytest.raises(ScoreRangeError) as exc_info:
        TraineeRecord("Trainee", score)

    assert exc_info.value.value == score
    assert exc_info.value.payload == score
