import json

from gradebook import storage
from gradebook.models import TraineeRecord
from gradebook.reports import demo_records, list_records, report, summarise
from gradebook.storage import add_record, load, read_records, save


def make_records():
    return [
        TraineeRecord("Bob", 55),
        TraineeRecord("Alice", 92, ["python"]),
        TraineeRecord("Cara", 78),
    ]


def test_list_records_sorts_and_filters():
    records = make_records()

    assert [record.name for record in list_records(records)] == [
        "Alice",
        "Cara",
        "Bob",
    ]
    assert [record.name for record in list_records(records, passing_only=True)] == [
        "Alice",
        "Cara",
    ]


def test_summarise_counts_scores_and_grades():
    assert summarise(make_records()) == {
        "count": 3,
        "mean": 75.0,
        "min": 55,
        "max": 92,
        "grades": {"F": 1, "A": 1, "B": 1},
    }


def test_summarise_handles_empty_input():
    assert summarise([]) == {
        "count": 0,
        "mean": 0,
        "min": 0,
        "max": 0,
        "grades": {},
    }


def test_report_uses_supplied_records():
    assert report(make_records())["count"] == 3


def test_demo_records_match_task_example():
    assert summarise(demo_records()) == {
        "count": 5,
        "mean": 78.4,
        "min": 55,
        "max": 92,
        "grades": {"A": 2, "B": 2, "C": 1},
    }


def test_save_load_round_trip(tmp_path):
    path = tmp_path / "records.json"
    records = make_records()

    save(records, path)

    assert load(path) == records
    assert json.loads(path.read_text(encoding="utf-8"))[0]["name"] == "Bob"


def test_read_records_supports_text_and_missing_files(tmp_path):
    text_path = tmp_path / "trainees.txt"
    text_path.write_text("Alice:92\n", encoding="utf-8")

    assert [record.name for record in read_records(text_path)] == ["Alice"]
    assert read_records(tmp_path / "missing.txt") == []


def test_add_record_prefers_json_store(tmp_path, monkeypatch):
    text_path = tmp_path / "trainees.txt"
    json_path = tmp_path / "trainees.json"
    text_path.write_text("Alice:92\n", encoding="utf-8")
    monkeypatch.setattr(storage, "DEFAULT_TEXT", text_path)
    monkeypatch.setattr(storage, "DEFAULT_JSON", json_path)

    assert [record.name for record in read_records()] == ["Alice"]

    add_record("Bob", 55)

    assert json_path.exists()
    assert [record.name for record in read_records()] == ["Alice", "Bob"]


def test_add_record_appends_to_text_file(tmp_path):
    path = tmp_path / "trainees.txt"

    add_record("Alice", 92, path)
    add_record("Bob", 55, path)

    assert [record.name for record in read_records(path)] == ["Alice", "Bob"]
