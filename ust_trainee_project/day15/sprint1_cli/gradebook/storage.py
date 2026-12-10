
import json
import logging
from pathlib import Path

from gradebook.models import TraineeRecord


logger = logging.getLogger(__name__)


def save_records(
    records: list[TraineeRecord],
    path: str | Path
) -> None:
    """Save trainee records to a JSON file."""

    data = [record.to_dict() for record in records]

    json_text = json.dumps(data, indent=4)

    Path(path).write_text(json_text, encoding="utf-8")

    logger.info("Saved %d records to %s", len(records), path)


def load_records(path: str | Path) -> list[TraineeRecord]:
    """Load trainee records from a JSON file."""

    file_path = Path(path)

    json_text = file_path.read_text(encoding="utf-8")

    data = json.loads(json_text)

    records = [
        TraineeRecord.from_dict(item)
        for item in data
    ]

    logger.info("Loaded %d records from %s", len(records), path)

    return records
