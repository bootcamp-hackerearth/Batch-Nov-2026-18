import sys

import pytest

import cli
from gradebook.errors import ScoreRangeError
from gradebook.models import TraineeRecord


@pytest.mark.parametrize(
    "argv",
    [
        ["load", "trainees.txt"],
        ["add", "Alice", "92"],
        ["list"],
        ["list", "--passing"],
        ["report"],
        ["save", "out.json"],
        ["fetch", "1"],
    ],
)
def test_parser_accepts_every_subcommand(argv):
    assert cli.build_parser().parse_args(argv).command == argv[0]


def test_main_loads_file(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["cli.py", "load", "trainees.txt"])
    monkeypatch.setattr(cli, "load_file", lambda path: [TraineeRecord("Alice", 92)])

    assert cli.main() == 0
    assert "loaded 1 records" in capsys.readouterr().out


def test_main_add_reports_gradebook_error(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["cli.py", "add", "Eve", "150"])

    def fail(name, score):
        raise ScoreRangeError(score)

    monkeypatch.setattr(cli, "add_record", fail)

    assert cli.main() == 1
    assert "error: score must be 0-100, got 150" in capsys.readouterr().err


def test_main_lists_records(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["cli.py", "list"])
    monkeypatch.setattr(
        cli,
        "list_records",
        lambda passing_only=False: [TraineeRecord("Alice", 92)],
    )

    assert cli.main() == 0
    assert "Alice: 92 (A)" in capsys.readouterr().out


def test_main_prints_report(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["cli.py", "report"])
    monkeypatch.setattr(cli, "report", lambda: {"count": 0})

    assert cli.main() == 0
    assert "{'count': 0}" in capsys.readouterr().out


def test_main_saves_records(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["cli.py", "save", "out.json"])
    monkeypatch.setattr(cli, "list_records", lambda: [TraineeRecord("Alice", 92)])
    monkeypatch.setattr(cli, "save", lambda records, path: None)

    assert cli.main() == 0
    assert "saved 1 records to out.json" in capsys.readouterr().out


def test_main_prints_fetch_result(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["cli.py", "fetch", "1"])
    monkeypatch.setattr(cli, "fetch", lambda trainee_id: {"id": trainee_id})

    assert cli.main() == 0
    assert "{'id': 1}" in capsys.readouterr().out
