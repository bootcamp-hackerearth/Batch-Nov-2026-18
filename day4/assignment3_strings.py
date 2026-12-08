"""Day 4 Assignment 3: String Processing and join()-Based Report Builder."""


def format_name(raw: str) -> str:
    """Strip outer whitespace and convert a name to title case.

    Args:
        raw: Unclean name string.

    Returns:
        Cleaned title-cased name.
    """
    return raw.strip().title()


def is_valid_email(email: str) -> bool:
    """Check basic email structure (one '@', non-empty local part, '.' in domain).

    Args:
        email: Email address string to validate.

    Returns:
        True if the address matches all three checks, else False.
    """
    if email.count('@') != 1:
        return False
    local, domain = email.split('@')
    return bool(local) and '.' in domain


def truncate(text: str, max_len: int, suffix: str = '...') -> str:
    """Truncate text to max_len characters using suffix when needed.

    Args:
        text: Input string.
        max_len: Maximum allowed length (must be > len(suffix)).
        suffix: Ending appended when text is shortened.

    Returns:
        Original string if within limit, otherwise truncated string with suffix.

    Raises:
        ValueError: If max_len <= len(suffix).
    """
    if max_len <= len(suffix):
        raise ValueError(f'max_len ({max_len}) must be > len(suffix) ({len(suffix)})')
    if len(text) <= max_len:
        return text
    return text[: max_len - len(suffix)] + suffix


def extract_domain(email: str) -> str:
    """Return the domain portion after '@' from an email address.

    Args:
        email: Valid email address containing '@'.

    Returns:
        Domain substring after '@'.

    Raises:
        ValueError: If '@' is missing.
    """
    if '@' not in email:
        raise ValueError(f'invalid email: {email!r}')
    return email.split('@', maxsplit=1)[1]


def build_trainee_table(
    names: list[str],
    emails: list[str],
    scores: list[int],
    sort_by: str | None = None,
) -> str:
    """Build an aligned trainee table string using list + join() (no +=).

    Args:
        names: Trainee names.
        emails: Trainee email addresses.
        scores: Trainee integer scores.
        sort_by: Stretch option — None, 'name', or 'score' (descending).

    Returns:
        Multi-line formatted table string.

    Raises:
        ValueError: If list lengths differ or sort_by is unknown.
    """
    if not (len(names) == len(emails) == len(scores)):
        raise ValueError('names, emails, and scores must have the same length')

    rows = [(format_name(n), e.strip(), s) for n, e, s in zip(names, emails, scores)]
    if sort_by == 'name':
        rows = sorted(rows, key=lambda r: r[0])
    elif sort_by == 'score':
        rows = sorted(rows, key=lambda r: -r[2])
    elif sort_by is not None:
        raise ValueError(f'unknown sort_by value: {sort_by!r}')

    lines = [
        f"{'Rank':>4}  {'Name':<18}  {'Email':<25}  {'Score':>5}",
        f"{'-' * 4}  {'-' * 18}  {'-' * 25}  {'-' * 5}",
    ]
    for rank, (name, email, score) in enumerate(rows, start=1):
        lines.append(f'{rank:>4}  {name:<18}  {email:<25}  {score:>5}')
    return '\n'.join(lines)


def main() -> None:
    """Run all Day 4 Assignment 3 demonstrations."""
    print("format_name('ALICE SMITH') ->", format_name('ALICE SMITH'))
    print("format_name('  bob jones ') ->", format_name('  bob jones '))
    print("is_valid_email('a@b.com') ->", is_valid_email('a@b.com'))
    print("is_valid_email('noatsign') ->", is_valid_email('noatsign'))
    print("is_valid_email('@nodomain') ->", is_valid_email('@nodomain'))
    print("truncate('Hello World', 8) ->", truncate('Hello World', 8))
    print("truncate('Hi', 10) ->", truncate('Hi', 10))
    print("extract_domain('a@ust.com') ->", extract_domain('a@ust.com'))
    print()
    print(
        build_trainee_table(
            ['alice smith', 'BOB JONES', 'charlie'],
            ['alice@ust.com', 'bob@gmail.com', 'charlie@ust.com'],
            [92, 55, 78],
            sort_by='score',
        )
    )


if __name__ == '__main__':
    main()

# Reflection:
# Because Python strings are immutable, concatenating inside a loop with `+=` allocates and
# copies a brand-new string on every step (`O(n^2)` work). Collecting lines into a list and
# joining once with `'\n'.join(lines)` pre-computes total length and allocates the output once (`O(n)`).
