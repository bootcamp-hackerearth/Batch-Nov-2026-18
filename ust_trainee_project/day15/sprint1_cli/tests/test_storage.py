
from gradebook.models import TraineeRecord
from gradebook.storage import save_records, load_records


def test_save_and_load_records(tmp_path):
    records = [
        TraineeRecord("Alice", 92),
        TraineeRecord("Bob", 55),
        TraineeRecord("Charlie", 75),
    ]

    file_path = tmp_path / "gradebook.json"

    # Save records
    save_records(records, file_path)

    # Verify file was created
    assert file_path.exists()

    # Restore records
    restored_records = load_records(file_path)

    # Verify original and restored records match
    assert restored_records == records


def test_save_empty_records(tmp_path):
    file_path = tmp_path / "empty.json"

    save_records([], file_path)

    restored_records = load_records(file_path)

    assert restored_records == []


def test_preserve_tags(tmp_path):
    alice = TraineeRecord("Alice", 92)
    alice.tags.append("Python")

    file_path = tmp_path / "tags.json"

    save_records([alice], file_path)

    restored = load_records(file_path)

    assert restored[0].tags == ["Python"]
