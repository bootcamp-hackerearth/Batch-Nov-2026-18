
import sys

import cli


def run_cli(monkeypatch, arguments):
    monkeypatch.setattr(sys, "argv", ["cli.py"] + arguments)
    return cli.main()


def test_load_command(tmp_path, monkeypatch, capsys):
    input_file = tmp_path / "trainees.txt"
    input_file.write_text(
        "Alice:92\nBob:55\n",
        encoding="utf-8"
    )

    state_file = tmp_path / "gradebook.json"
    monkeypatch.setattr(cli, "STATE_FILE", state_file)

    result = run_cli(monkeypatch, ["load", str(input_file)])

    output = capsys.readouterr().out

    assert result == 0
    assert "Successfully loaded 2 records" in output
    assert state_file.exists()


def test_add_command(tmp_path, monkeypatch, capsys):
    state_file = tmp_path / "gradebook.json"
    monkeypatch.setattr(cli, "STATE_FILE", state_file)

    result = run_cli(monkeypatch, ["add", "Frank", "85"])

    output = capsys.readouterr().out

    assert result == 0
    assert "Added Frank successfully" in output


def test_list_command(tmp_path, monkeypatch, capsys):
    state_file = tmp_path / "gradebook.json"
    monkeypatch.setattr(cli, "STATE_FILE", state_file)

    # First add a record
    run_cli(monkeypatch, ["add", "Alice", "92"])

    # Then list records
    result = run_cli(monkeypatch, ["list"])

    output = capsys.readouterr().out

    assert result == 0
    assert "Alice" in output
    assert "Score: 92" in output


def test_invalid_score(tmp_path, monkeypatch, capsys):
    state_file = tmp_path / "gradebook.json"
    monkeypatch.setattr(cli, "STATE_FILE", state_file)

    result = run_cli(monkeypatch, ["add", "Alice", "150"])

    output = capsys.readouterr().out

    assert result == 1
    assert "Score must be 0-100" in output


def test_report_command(tmp_path, monkeypatch, capsys):
    state_file = tmp_path / "gradebook.json"
    monkeypatch.setattr(cli, "STATE_FILE", state_file)

    run_cli(monkeypatch, ["add", "Alice", "92"])
    run_cli(monkeypatch, ["add", "Bob", "55"])

    result = run_cli(monkeypatch, ["report"])

    output = capsys.readouterr().out

    assert result == 0
    assert "Total trainees: 2" in output
    assert "Minimum score: 55" in output
    assert "Maximum score: 92" in output
