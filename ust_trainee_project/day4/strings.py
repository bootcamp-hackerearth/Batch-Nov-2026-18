def format_name(raw: str) -> str:
    """Strip surrounding whitespace and convert a name to title case."""
    return raw.strip().title()


def is_valid_email(email: str) -> bool:
    """Validate basic email structure: single @, local part, and dot in domain."""
    if email.count("@") != 1:
        return False
    local, domain = email.split("@")
    return bool(local) and "." in domain


def truncate(text: str, max_len: int, suffix: str = "...") -> str:
    """Truncate text to max_len appending suffix when needed."""
    if max_len <= len(suffix):
        raise ValueError("max_len must be greater than len(suffix)")
    if len(text) <= max_len:
        return text
    return text[: max_len - len(suffix)] + suffix


def extract_domain(email: str) -> str:
    """Return the domain portion after @ from a valid email string."""
    if not is_valid_email(email):
        raise ValueError(f"Invalid email: {email}")
    return email.split("@")[1]


def build_trainee_table(
    names: list[str], emails: list[str], scores: list[int]
) -> str:
    """Build an aligned trainee report table using a list and str.join()."""
    if not (len(names) == len(emails) == len(scores)):
        raise ValueError("names, emails, and scores must have equal length")
    header = f"{'Rank':>4}  {'Name':<18}  {'Email':<25}  {'Score':>5}"
    lines = [header, "-" * len(header)]
    for idx, (name, email, score) in enumerate(zip(names, emails, scores), start=1):
        row = f"{idx:>4}  {format_name(name):<18}  {email.strip():<25}  {score:>5}"
        lines.append(row)
    return "\n".join(lines)


if __name__ == "__main__":
    print(format_name("ALICE SMITH"))
    print(is_valid_email("a@b.com"))
    print(truncate("Hello World", 8))
    print(extract_domain("a@ust.com"))
    print(
        build_trainee_table(
            ["alice smith", "bob jones"],
            ["alice@gmail.com", "bob@gmail.com"],
            [92, 55],
        )
    )