"""Assignment 3: pytest fundamentals over Day 13's gradebook package."""

from pathlib import Path
import pytest

from assignment2_dataclasses import ScoreRangeError, TraineeRecord
from gradebook.grading import grade, passing
from gradebook.parsing import parse_line


# --- Task 1: Arrange / Act / Assert & Fixtures ---


def test_parse_line_happy_path() -> None:
    # Arrange
    raw = " alice : 92 "

    # Act
    name, score = parse_line(raw)

    # Assert
    assert name == "Alice"
    assert score == 92


def test_grade_happy_path() -> None:
    # Arrange
    score = 85

    # Act
    result = grade(score)

    # Assert
    assert result == "B"


def test_roster_fixture_passing(roster: list[TraineeRecord]) -> None:
    # Arrange
    passing_records = passing([(r.name, r.score) for r in roster])

    # Act
    names = [entry[0] for entry in passing_records]

    # Assert
    assert "Alice" in names


def test_scores_file_fixture_reads_lines(scores_file: Path) -> None:
    # Arrange
    parsed_pairs = [
        parse_line(line)
        for line in scores_file.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]

    # Act
    names = [name for name, _ in parsed_pairs]

    # Assert
    assert names == ["Alice", "Bob", "Charlie"]


# Paste your captured `pytest -v` green output and deliberate diff-failure output
# as comments below after running them:
#
# Green `pytest -v` output:
# <paste passing pytest -v lines here>
#
# Deliberate failure diff output (before reverting):
# <paste AssertionError diff lines here>


# --- Task 2: Parametrize & pytest.raises ---


@pytest.mark.parametrize(
    ("raw_line", "expected"),
    [
        ("BOB: 55", ("Bob", 55)),
        ("alice:0", ("Alice", 0)),
        ("dana:100", ("Dana", 100)),
        ("  eve : 75 ", ("Eve", 75)),
        ("frank: 88", ("Frank", 88)),
    ],
)
def test_parse_line_valid_and_boundary_cases(
    raw_line: str, expected: tuple[str, int]
) -> None:
    assert parse_line(raw_line) == expected


@pytest.mark.parametrize(
    "bad_line",
    [
        "alice-92",
        "no_colon_here",
        ":92",
        "alice:",
        "alice:not_a_number",
    ],
)
def test_parse_line_invalid_raises_value_or_format_error(bad_line: str) -> None:
    # Adjust exception class if your `gradebook.parsing` raises a custom RecordFormatError.
    with pytest.raises((ValueError, KeyError)):
        parse_line(bad_line)


def test_score_range_error_payload() -> None:
    # Arrange & Act
    with pytest.raises(ScoreRangeError) as exc_info:
        TraineeRecord("Eve", 150)

    # Assert
    assert exc_info.value.value == 150


# Reflection:
# If a reviewer asks to change a grading boundary live during review, having this pytest
# suite turns a stressful edit into a tight, verifiable loop. I can update the grading logic
# and expected test values, run `pytest -v` immediately to see which tests fail or pass, and
# prove that existing behavior still holds without guessing or manually re-testing every case.