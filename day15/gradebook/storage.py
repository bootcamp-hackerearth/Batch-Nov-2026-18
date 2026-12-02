import json
from pathlib import Path

from gradebook.errors import GradebookError
from gradebook.models import TraineeRecord

STATE_FILE = Path('gradebook_state.json')


def save(records: list[TraineeRecord], path: str | Path = STATE_FILE) -> Path:
    target = Path(path)
    with target.open('w', encoding='utf-8') as f:
        json.dump([r.to_dict() for r in records], f, indent=2)
    return target
def load(path: str | Path = STATE_FILE) -> list[TraineeRecord]:
    source = Path(path)
    try:
        with source.open(encoding='utf-8') as f:
            data = json.load(f)
        return [TraineeRecord.from_dict(item) for item in data]
    except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError) as e:
        raise GradebookError(f'cannot load {source}: {e}') from e
def load_or_empty(path: str | Path = STATE_FILE) -> list[TraineeRecord]:
    target = Path(path)
    return load(target) if target.exists() else []
def add_record(name: str, score: int, path: str | Path = STATE_FILE) -> TraineeRecord:
    record = TraineeRecord(name.strip().title(), score)
    records = load_or_empty(path)
    records.append(record)
    save(records, path)
    return record
