from errors import RecordFormatError, ScoreRangeError

PASS_MARK = 60


def parse_line(raw: str) -> tuple[str, int]:
    """Parse 'name:score' into (Name, score)."""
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

    if not 0 <= score <= 100:
        raise ScoreRangeError(score)
    return name, score


def grade(score: int) -> str:
    """Convert score to letter grade."""
    if not 0 <= score <= 100:
        raise ScoreRangeError(score)
    if score >= 90:
        return 'A'
    if score >= 80:
        return 'B'
    if score >= 70:
        return 'C'
    return 'D' if score >= PASS_MARK else 'F'
