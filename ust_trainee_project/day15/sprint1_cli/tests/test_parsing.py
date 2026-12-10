
import pytest

from gradebook.parsing import parse_line, load_file
from gradebook.models import TraineeRecord
from gradebook.errors import RecordFormatError


def test_parse_valid_line():
    record = parse_line("Alice:92")

    assert record == TraineeRecord("Alice", 92)


@pytest.mark.parametrize(
    "raw",
    [
        "WrongFormat",
        "David:abc",
        ":85",
        "Alice:",
    ]
)
def test_parse_invalid_lines(raw):
    with pytest.raises(RecordFormatError):
        parse_line(raw)


def test_parse_line_with_spaces():
    record = parse_line("  alice : 92  ")

    assert record.name == "Alice"
    assert record.score == 92


def test_load_file_skips_invalid_rows(tmp_path):
    file_path = tmp_path / "trainees.txt"

    file_path.write_text(
        "Alice:92\n"
        "WrongFormat\n"
        "Bob:55\n"
        "David:abc\n",
        encoding="utf-8"
    )

    records = load_file(file_path)

    assert len(records) == 2
    assert records[0].name == "Alice"
    assert records[1].name == "Bob"
