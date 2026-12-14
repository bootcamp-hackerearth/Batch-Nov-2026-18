import json
from pathlib import Path

from .models import TraineeRecord
from .parsing import load_file

DEFAULT_TEXT = Path("trainees.txt")
DEFAULT_JSON = Path("trainees.json")


def save(records: list[TraineeRecord], path: str | Path) -> None:
    payload = [record.to_dict() for record in records]
    Path(path).write_text(json.dumps(payload, indent=2), encoding="utf-8")


def load(path: str | Path) -> list[TraineeRecord]:
    payload = json.loads(Path(path).read_text(encoding="utf-8"))
    return [TraineeRecord.from_dict(item) for item in payload]


def read_records(path: str | Path | None = None) -> list[TraineeRecord]:
    if path is None:
        if DEFAULT_JSON.exists():
            return load(DEFAULT_JSON)
        path = DEFAULT_TEXT
    target = Path(path)
    if not target.exists():
        return []
    return load(target) if target.suffix.lower() == ".json" else load_file(str(target))


def add_record(
    name: str, score: int, path: str | Path | None = None
) -> TraineeRecord:
    record = TraineeRecord(name, score)
    if path is None:
        target = DEFAULT_JSON
        records = read_records()
    else:
        target = Path(path)
        records = read_records(target)
    records.append(record)
    if target.suffix.lower() == ".json":
        save(records, target)
    else:
        with target.open("a", encoding="utf-8") as file:
            file.write(f"{record.name}:{record.score}\n")
    return record
