import logging

import pytest

from gradebook.errors import RecordFormatError
from gradebook.models import TraineeRecord
from gradebook.parsing import load_file, parse_line


def test_parse_line_returns_record():
    record = parse_line("  bob : 55 ")

    assert isinstance(record, TraineeRecord)
    assert (record.name, record.score, record.grade, record.tags) == (
        "Bob",
        55,
        "F",
        [],
    )


@pytest.mark.parametrize(
    "raw",
    ["NoColon", ":55", "Bob:abc", "Bob:150", "Bob:"],
)
def test_parse_line_rejects_malformed_records(raw):
    with pytest.raises(RecordFormatError) as exc_info:
        parse_line(raw)

    assert isinstance(exc_info.value.__cause__, ValueError)


def test_load_file_skips_bad_lines_with_warning(tmp_path, caplog):
    path = tmp_path / "trainees.txt"
    path.write_text("Alice:92\n\nbad line\nBob:55\n", encoding="utf-8")

    with caplog.at_level(logging.WARNING):
        records = load_file(str(path))

    assert [(record.name, record.score) for record in records] == [
        ("Alice", 92),
        ("Bob", 55),
    ]
    assert "Skipping" in caplog.text
