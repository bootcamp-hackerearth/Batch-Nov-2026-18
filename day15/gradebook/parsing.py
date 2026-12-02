import logging
from pathlib import Path

from gradebook.errors import GradebookError, RecordFormatError
from gradebook.models import TraineeRecord

log = logging.getLogger(__name__)
def parse_line(raw: str) -> TraineeRecord:
    if ':' not in raw:
        raise RecordFormatError(f'missing colon: {raw}')

    name, score_text = raw.split(':', 1)
    name = name.strip().title()
    if not name:
        raise RecordFormatError('empty name')

    try:
        score = int(score_text.strip())
    except ValueError as e:
        raise RecordFormatError(f'bad score: {raw}') from e

    return TraineeRecord(name, score)
def load_file(path: str | Path) -> list[TraineeRecord]:
    file_path = Path(path)
    if not file_path.exists():
        raise GradebookError(f'file not found: {file_path}')

    records: list[TraineeRecord] = []
    for line in file_path.read_text(encoding='utf-8').splitlines():
        if not line.strip():
            continue
        try:
            records.append(parse_line(line))
        except GradebookError as e:
            log.warning('skipping %r (%s)', line, e)
    return records
