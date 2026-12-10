
from gradebook.models import TraineeRecord
from gradebook.reports import list_records, summarise


def sample_records():
    return [
        TraineeRecord("Alice", 92),
        TraineeRecord("Bob", 55),
        TraineeRecord("Charlie", 75),
        TraineeRecord("David", 88),
        TraineeRecord("Eva", 63),
    ]


def test_list_records_sorted():
    records = list_records(sample_records())

    assert [r.score for r in records] == [92, 88, 75, 63, 55]


def test_list_passing_records():
    records = list_records(sample_records(), passing_only=True)

    assert [r.score for r in records] == [92, 88, 75, 63]


def test_summarise_records():
    result = summarise(sample_records())

    assert result["count"] == 5
    assert result["mean"] == 74.6
    assert result["min"] == 55
    assert result["max"] == 92
    assert result["grades"] == {
        "A": 2,
        "F": 1,
        "B": 1,
        "C": 1
    }


def test_summarise_empty_records():
    result = summarise([])

    assert result == {
        "count": 0,
        "mean": 0.0,
        "min": None,
        "max": None,
        "grades": {}
    }
