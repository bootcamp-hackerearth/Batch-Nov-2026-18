from datetime import date, datetime, timedelta
import json
import logging
from pathlib import Path

from gradebook import grade, parse_line

log = logging.getLogger(__name__)
DATA_DIR = Path(__file__).parent / 'data'


def write_results(data_dir: Path) -> Path:
    """Write scores.txt, parse it with gradebook, and save results.json."""
    data_dir.mkdir(exist_ok=True)
    scores_file = data_dir / 'scores.txt'
    results_file = data_dir / 'results.json'

    scores_file.write_text('alice:92\nbob:55\ncharlie:84\ndiana:73\nevan:61\n')

    records = [
        parse_line(line)
        for line in scores_file.read_text().splitlines()
        if line.strip()
    ]

    payload = {
        'generated': datetime.now().isoformat(timespec='seconds'),
        'count': len(records),
        'records': [
            {'name': name, 'score': score, 'grade': grade(score)}
            for name, score in records
        ],
    }

    with results_file.open('w') as f:
        json.dump(payload, f, indent=2)

    log.info('saved %d records to %s', payload['count'], results_file.name)
    return results_file


def read_and_check(results_file: Path) -> None:
    """Load results.json, check the count, and format the timestamp."""
    with results_file.open() as f:
        parsed = json.load(f)

    if parsed['count'] != len(parsed['records']):
        raise ValueError('record count mismatch')

    dt = datetime.strptime(parsed['generated'], '%Y-%m-%dT%H:%M:%S')
    log.info('verified %d records, generated %s', parsed['count'], dt.strftime('%d %b %Y, %H:%M'))


def days_until(deadline_iso: str) -> int:
    """Return days from today until a YYYY-MM-DD date."""
    return (date.fromisoformat(deadline_iso) - date.today()).days


def test_bad_json(raw: str) -> None:
    """Log the error position when JSON parsing fails."""
    try:
        json.loads(raw)
    except json.JSONDecodeError as e:
        log.error('bad json: %s (line %d, col %d, pos %d)', e.msg, e.lineno, e.colno, e.pos)


def list_json_files(data_dir: Path) -> None:
    """Stretch: log each .json file in data_dir and its generated timestamp."""
    for path in data_dir.glob('*.json'):
        try:
            with path.open() as f:
                data = json.load(f)
            log.info('%s -> %s', path.name, data['generated'])
        except (OSError, json.JSONDecodeError, KeyError) as e:
            log.warning('skipping %s: %s', path.name, e)


def main() -> None:
    results_file = write_results(DATA_DIR)
    read_and_check(results_file)

    next_month = (date.today() + timedelta(days=30)).isoformat()
    log.info('days until %s: %d', next_month, days_until(next_month))

    test_bad_json('{"name": "Alice", "score": }')
    list_json_files(DATA_DIR)


if __name__ == '__main__':
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s %(levelname)-8s %(name)s: %(message)s',
    )
    main()


# Reflection:
# ISO 8601 is the same everywhere, sorts in date order as plain text, and is easy
# for any language to parse. If programs pass '29/07/26' instead, DD/MM vs MM/DD
# gets confused across regions, 2-digit years lose the century, and text sorting
# puts '29/07/26' after '01/12/26'.
