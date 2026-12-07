from reports.mttr import calculate_mttr
from reports.repeats import find_repeat_failures


def test_mttr_average():
    assert calculate_mttr([30, 60, 90]) == {
        "mttr_min": 60.0,
        "count": 3,
    }


def test_mttr_empty_records():
    assert calculate_mttr([]) == {
        "mttr_min": 0,
        "count": 0,
    }


def test_no_repeat_failures():
    assert find_repeat_failures([], [], []) == []