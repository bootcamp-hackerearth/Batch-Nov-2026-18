
import logging
from pathlib import Path

from gradebook.errors import GradebookError, RecordFormatError
from gradebook.models import TraineeRecord


logger = logging.getLogger(__name__)


def parse_line(raw: str) -> TraineeRecord:
    try:
        if ":" not in raw:
            raise ValueError("Missing ':' separator")

        name, score_text = raw.split(":", 1)

        name = name.strip().title()
        score = int(score_text.strip())

        if not name:
            raise ValueError("Name cannot be empty")

    except ValueError as exc:
        raise RecordFormatError(
            f"Invalid record {raw!r}: {exc}"
        ) from exc

    return TraineeRecord(name=name, score=score)


def load_file(path: str | Path) -> list[TraineeRecord]:
    records = []

    file_path = Path(path)
    lines = file_path.read_text(encoding="utf-8").splitlines()

    for line_number, raw in enumerate(lines, start=1):
        if not raw.strip():
            continue

        try:
            record = parse_line(raw)
            records.append(record)

        except GradebookError as exc:
            logger.warning(
                "Skipping line %d: %s",
                line_number,
                exc
            )

    return records
