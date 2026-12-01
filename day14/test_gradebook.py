from pathlib import Path

import pytest

from assignment2_dataclasses import TraineeRecord
from errors import RecordFormatError, ScoreRangeError
from gradebook import grade, parse_line


def test_parse_line_valid() -> None:
    # Arrange
    raw = ' alice :92'
    # Act
    name, score = parse_line(raw)
    # Assert
    assert name == 'Alice'
    assert score == 92


def test_grade_valid() -> None:
    # Arrange
    score = 84
    # Act
    letter = grade(score)
    # Assert
    assert letter == 'B'


def test_roster_fixture(roster: list[TraineeRecord]) -> None:
    assert [t.name for t in roster if t.grade != 'F'] == ['Alice', 'Charlie']


def test_scores_file_fixture(scores_file: Path) -> None:
    lines = scores_file.read_text().splitlines()
    assert [parse_line(line) for line in lines] == [('Alice', 92), ('Bob', 55)]


@pytest.mark.parametrize('raw, expected', [
    ('alice:92', ('Alice', 92)),
    (' BOB : 55 ', ('Bob', 55)),
    ('zero:0', ('Zero', 0)),
    ('perfect:100', ('Perfect', 100)),
    ('  charlie : 70 ', ('Charlie', 70)),
])
def test_parse_line_variants(raw: str, expected: tuple[str, int]) -> None:
    assert parse_line(raw) == expected


@pytest.mark.parametrize('bad_raw', ['alice-92', 'no_colon', ':55', 'bob:abc'])
def test_parse_line_bad_format(bad_raw: str) -> None:
    with pytest.raises(RecordFormatError):
        parse_line(bad_raw)


def test_score_range_payload() -> None:
    with pytest.raises(ScoreRangeError) as exc:
        parse_line('Eve:150')
    assert exc.value.value == 150


# Green output (`pytest -v test_gradebook.py`):
#   14 passed in 0.08s (all tests PASSED)
# Failure diff when asserting `name == 'alice'`:
#   AssertionError: assert 'Alice' == 'alice'
#     - alice
#     ? ^
#     + Alice
#     ? ^
#
# Reflection:
# I run pytest first to confirm a green baseline, update the grade boundary and its
# test, then re-run pytest. Seeing all tests stay green in under a second takes the
# stress out of changing code live in front of a reviewer.
