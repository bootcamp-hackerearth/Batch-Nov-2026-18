PASS_MARK = 60


def parse_line(raw: str) -> tuple[str, int]:
    """Split a 'name:score' line into (Name, score)."""
    if ':' not in raw:
        raise ValueError(f'expected name:score, got {raw}')

    name, score_text = raw.split(':', 1)
    name = name.strip().title()
    if not name:
        raise ValueError('name cannot be empty')

    score = int(score_text.strip())
    if score < 0 or score > 100:
        raise ValueError(f'score must be 0-100, got {score}')

    return name, score


# Running `python -m gradebook.parsing` runs this block and prints ('Demo', 75).
# Importing it from another file skips this block because __name__ is 'gradebook.parsing'.
if __name__ == '__main__':
    print(parse_line('demo:75'))
