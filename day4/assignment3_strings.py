"""Day 4 Assignment 3: String Processing & Report Builder."""


def format_name(raw: str) -> str:
    """Strip whitespace and title-case a name."""
    return raw.strip().title()


def is_valid_email(email: str) -> bool:
    """Return True if email has one '@', non-empty local part, and '.' in domain."""
    if email.count('@') != 1:
        return False
    local, domain = email.split('@')
    return bool(local) and '.' in domain


def truncate(text: str, max_len: int, suffix: str = '...') -> str:
    """Truncate text to max_len using suffix if longer.

    Args:
        text: Input string.
        max_len: Max length allowed (> len(suffix)).
        suffix: Ending appended when truncated.
    Returns:
        Original or truncated string.
    Raises:
        ValueError: If max_len <= len(suffix).
    """
    if max_len <= len(suffix):
        raise ValueError('max_len must be greater than len(suffix)')
    return text if len(text) <= max_len else text[: max_len - len(suffix)] + suffix


def extract_domain(email: str) -> str:
    """Return the domain substring after '@'."""
    return email.split('@', maxsplit=1)[1]


def build_trainee_table(
    names: list[str], emails: list[str], scores: list[int], sort_by: str | None = None
) -> str:
    """Build an aligned trainee table with list + join() (Stretch sort_by supported).

    Args:
        names: Trainee names.
        emails: Email addresses.
        scores: Integer scores.
        sort_by: Optional 'name', 'score', or None.
    Returns:
        Multi-line table string.
    Raises:
        ValueError: If list lengths differ.
    """
    if not (len(names) == len(emails) == len(scores)):
        raise ValueError('All three lists must have the same length')

    rows = [(format_name(n), e.strip(), s) for n, e, s in zip(names, emails, scores)]
    if sort_by == 'name':
        rows = sorted(rows, key=lambda r: r[0])
    elif sort_by == 'score':
        rows = sorted(rows, key=lambda r: -r[2])

    lines = [
        f"{'Rank':>4}  {'Name':<18}  {'Email':<25}  {'Score':>5}",
        f"{'-' * 4}  {'-' * 18}  {'-' * 25}  {'-' * 5}",
    ]
    for rank, (name, email, score) in enumerate(rows, start=1):
        lines.append(f'{rank:>4}  {name:<18}  {email:<25}  {score:>5}')
    return '\n'.join(lines)


if __name__ == '__main__':
    print(format_name('  bob jones '), '|', is_valid_email('a@b.com'), is_valid_email('@bad'))
    print(truncate('Hello World', 8), '|', truncate('Hi', 10), '|', extract_domain('a@ust.com'))
    print(build_trainee_table(['alice smith', 'BOB'], ['alice@ust.com', 'bob@gmail.com'], [92, 55], sort_by='score'))

# Reflection: Because strings are immutable, repeated `+=` creates a new string copy every step
# (O(n^2)), whereas collecting lines in a list and calling `'\n'.join(lines)` allocates once (O(n)).
