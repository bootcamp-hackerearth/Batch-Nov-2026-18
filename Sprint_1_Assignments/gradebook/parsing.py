import logging
from pathlib import Path

from .errors import RecordFormatError
from .models import TraineeRecord

logger = logging.getLogger(__name__)
PASS_MARK = 60


def parse_line(raw: str) -> TraineeRecord:
    try:
        name, score = raw.split(":", 1)
        name = name.strip().title()
        if not name:
            raise ValueError("name cannot be empty")
        return TraineeRecord(name, int(score))
    except ValueError as exc:
        raise RecordFormatError(
            f"invalid record {raw.strip()!r} (expected name:score): {exc}"
        ) from exc


def load_file(path: str) -> list[TraineeRecord]:
    records: list[TraineeRecord] = []
    with Path(path).open(encoding="utf-8") as file:
        for line_number, raw in enumerate(file, 1):
            if not raw.strip():
                continue
            try:
                records.append(parse_line(raw))
            except RecordFormatError as exc:
                logger.warning("Skipping %s line %d: %s", path, line_number, exc)
    return records
