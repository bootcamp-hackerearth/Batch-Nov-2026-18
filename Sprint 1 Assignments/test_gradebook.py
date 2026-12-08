import pytest

from gradebook import (
    RecordFormatError,
    ScoreRangeError,
    TraineeRecord,
    grade,
    parse_line,
)


@pytest.fixture
def roster():
    return [
        TraineeRecord("Alice", 92),
        TraineeRecord("Bob", 55),
        TraineeRecord("Cara", 78),
    ]


@pytest.fixture
def scores_file(tmp_path):
    path = tmp_path / "scores.txt"
    path.write_text("Alice:92\nBob:55\n\nCara:78\n", encoding="utf-8")
    return path


def test_parse_line_valid():
    # Arrange
    raw = "  bob : 55 "
    # Act
    record = parse_line(raw)
    # Assert
    assert record.name == "Bob"
    assert record.score == 55


def test_grade_happy_path():
    # Arrange
    score = 92
    # Act
    letter = grade(score)
    # Assert
    assert letter == "A"


def test_roster_grades(roster):
    # Arrange
    expected = ["A", "F", "B"]
    # Act
    letters = [record.grade for record in roster]
    # Assert
    assert letters == expected


def test_scores_file_parses(scores_file):
    # Arrange
    lines = [line for line in scores_file.read_text().splitlines() if line.strip()]
    # Act
    records = [parse_line(line) for line in lines]
    # Assert
    assert [(record.name, record.score) for record in records] == [
        ("Alice", 92),
        ("Bob", 55),
        ("Cara", 78),
    ]


@pytest.mark.parametrize(("raw", "expected"), [
    ("  BOB : 55 ", ("Bob", 55)),
    ("alice:92", ("Alice", 92)),
    ("cara:0", ("Cara", 0)),
    ("dev:100", ("Dev", 100)),
    (" eve :  78  ", ("Eve", 78)),
])
def test_parse_line_cases(raw, expected):
    # Act
    result = parse_line(raw)
    # Assert
    assert (result.name, result.score) == expected


@pytest.mark.parametrize("raw", ["NoColon", ":55", "Bob:abc", "Bob:150"])
def test_parse_line_malformed(raw):
    # Act
    with pytest.raises(RecordFormatError):
        parse_line(raw)


def test_score_range_error_payload():
    # Act
    with pytest.raises(ScoreRangeError) as exc:
        TraineeRecord("Mia", 150)
    # Assert
    assert exc.value.value == 150


# $ pytest -v
# test_gradebook.py::test_parse_line_valid PASSED                          [  7%]
# test_gradebook.py::test_grade_happy_path PASSED                          [ 14%]
# test_gradebook.py::test_roster_grades PASSED                             [ 21%]
# test_gradebook.py::test_scores_file_parses PASSED                        [ 28%]
# test_gradebook.py::test_parse_line_cases[  BOB : 55 -expected0] PASSED   [ 35%]
# test_gradebook.py::test_parse_line_cases[alice:92-expected1] PASSED      [ 42%]
# test_gradebook.py::test_parse_line_cases[cara:0-expected2] PASSED        [ 50%]
# test_gradebook.py::test_parse_line_cases[dev:100-expected3] PASSED       [ 57%]
# test_gradebook.py::test_parse_line_cases[ eve :  78  -expected4] PASSED  [ 64%]
# test_gradebook.py::test_parse_line_malformed[NoColon] PASSED             [ 71%]
# test_gradebook.py::test_parse_line_malformed[:55] PASSED                 [ 78%]
# test_gradebook.py::test_parse_line_malformed[Bob:abc] PASSED             [ 85%]
# test_gradebook.py::test_parse_line_malformed[Bob:150] PASSED             [ 92%]
# test_gradebook.py::test_score_range_error_payload PASSED                 [100%]
# ============================== 14 passed in 0.10s =============================

# Deliberate break: assert name == "bob"
# E       AssertionError: assert 'Bob' == 'bob'
# E         - bob
# E         + Bob
