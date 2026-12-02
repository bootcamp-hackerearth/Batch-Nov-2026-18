from pathlib import Path
import sys
from unittest.mock import Mock, patch

import pytest
import requests

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import cli
from gradebook import (
    GradebookError,
    RecordFormatError,
    ScoreRangeError,
    TraineeRecord,
    add_record,
    fetch,
    grade,
    list_records,
    load,
    load_file,
    parse_line,
    save,
    summarise,
)


@pytest.fixture
def roster() -> list[TraineeRecord]:
    return [
        TraineeRecord('Alice', 92, ['python']),
        TraineeRecord('Bob', 55),
        TraineeRecord('Charlie', 84),
        TraineeRecord('Diana', 73),
        TraineeRecord('Evan', 88),
    ]


def test_parse_line_valid() -> None:
    rec = parse_line(' alice : 92 ')
    assert rec.name == 'Alice'
    assert rec.score == 92
    assert rec.grade == 'A'


@pytest.mark.parametrize('bad_raw', ['alice-92', 'no_colon', ':55', 'bob:abc'])
def test_parse_line_bad_format(bad_raw: str) -> None:
    with pytest.raises(RecordFormatError):
        parse_line(bad_raw)


def test_score_range_payload() -> None:
    with pytest.raises(ScoreRangeError) as exc:
        parse_line('Eve:150')
    assert exc.value.value == 150


@pytest.mark.parametrize(
    'score, expected',
    [(100, 'A'), (90, 'A'), (89, 'B'), (80, 'B'), (79, 'C'), (70, 'C'), (69, 'D'), (60, 'D'), (59, 'F'), (0, 'F')],
)
def test_grade_boundaries(score: int, expected: str) -> None:
    assert grade(score) == expected


def test_load_file_skips_bad_lines(tmp_path: Path) -> None:
    f = tmp_path / 'trainees.txt'
    f.write_text('alice:92\nbad_line\nbob:55\n', encoding='utf-8')
    assert [r.name for r in load_file(f)] == ['Alice', 'Bob']


def test_list_and_summarise(roster: list[TraineeRecord]) -> None:
    assert [r.name for r in list_records(roster, passing_only=True)] == ['Alice', 'Evan', 'Charlie', 'Diana']
    assert summarise(roster) == {'count': 5, 'mean': 78.4, 'min': 55, 'max': 92, 'grades': {'A': 1, 'B': 2, 'C': 1, 'F': 1}}


def test_save_and_load_round_trip(tmp_path: Path, roster: list[TraineeRecord]) -> None:
    state = tmp_path / 'state.json'
    save(roster, state)
    assert load(state) == roster


def test_add_record_and_bad_json(tmp_path: Path) -> None:
    state = tmp_path / 'state.json'
    assert add_record('frank', 85, state) == TraineeRecord('Frank', 85)
    bad = tmp_path / 'bad.json'
    bad.write_text('{bad', encoding='utf-8')
    with pytest.raises(GradebookError):
        load(bad)


def test_fetch_success_and_failures() -> None:
    fake = Mock()
    fake.json.return_value = {'id': 3, 'name': 'Alice'}
    with patch('gradebook.services.requests.get', return_value=fake):
        assert fetch(3) == {'id': 3, 'name': 'Alice'}

    with patch('gradebook.services.requests.get', side_effect=requests.exceptions.Timeout):
        assert fetch(3) is None

    with patch('gradebook.services.requests.get', side_effect=requests.exceptions.ConnectionError):
        assert fetch(3) is None

    err_resp = Mock(status_code=404)
    err_resp.raise_for_status.side_effect = requests.exceptions.HTTPError(response=err_resp)
    with patch('gradebook.services.requests.get', return_value=err_resp):
        assert fetch(999) is None


def test_cli_flow(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.chdir(tmp_path)
    txt = tmp_path / 'trainees.txt'
    txt.write_text('alice:92\nbob:55\n', encoding='utf-8')

    assert cli.main(['load', str(txt)]) == 0
    assert cli.main(['list', '--passing']) == 0
    assert 'Alice: 92 (A)' in capsys.readouterr().out

    assert cli.main(['add', 'Eve', '150']) == 1
    assert 'score must be 0-100, got 150' in capsys.readouterr().err
