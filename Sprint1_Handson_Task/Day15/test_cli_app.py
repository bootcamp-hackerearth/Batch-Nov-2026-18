
import pytest

from cli_app import (
    calculate_total,
    calculate_average,
    get_result
)


@pytest.fixture
def sample_marks():
    return [80, 75, 90]


def test_calculate_total(sample_marks):
    assert calculate_total(sample_marks) == 245


def test_calculate_average(sample_marks):
    assert calculate_average(sample_marks) == pytest.approx(81.67, abs=0.01)


@pytest.mark.parametrize(
    "average, expected",
    [
        (80, "Pass"),
        (60, "Pass"),
        (45, "Fail"),
        (30, "Fail")
    ]
)
def test_get_result(average, expected):
    assert get_result(average) == expected


def test_empty_marks():
    with pytest.raises(ValueError):
        calculate_average([])
