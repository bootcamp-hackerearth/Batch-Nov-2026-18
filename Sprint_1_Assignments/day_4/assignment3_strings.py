def format_name(raw: str) -> str:
    """Strip surrounding whitespace and title-case the name."""
    return raw.strip().title()


def is_valid_email(email: str) -> bool:
    """Return True only for one '@', text before it, and a '.' after it."""
    if email.count("@") != 1:
        return False
    local, domain = email.split("@")
    return bool(local) and "." in domain


def truncate(text: str, max_len: int, suffix: str = "...") -> str:
    """Shorten ``text`` to ``max_len`` characters, ending with ``suffix``."""
    if max_len <= len(suffix):
        raise ValueError("max_len must be greater than the suffix length")
    if len(text) <= max_len:
        return text
    return text[: max_len - len(suffix)] + suffix


def extract_domain(email: str) -> str:
    """Return the part of ``email`` after the '@'."""
    _, _, domain = email.partition("@")
    return domain


def build_trainee_table(names: list[str], emails: list[str], scores: list[int]) -> str:
    """Return a formatted trainee table built from a list joined by newlines."""
    if not (len(names) == len(emails) == len(scores)):
        raise ValueError("names, emails, and scores must all have the same length")

    # Rank uses a 4-wide field so the numbers line up under "Rank" and "----".
    lines = [
        f"{'Rank':>4}  {'Name':<18}  {'Email':<25}  {'Score':>4}",
        f"{'-' * 4:>4}  {'-' * 18:<18}  {'-' * 25:<25}  {'-' * 4:>4}",
    ]
    for rank, (name, email, score) in enumerate(zip(names, emails, scores), start=1):
        lines.append(f"{rank:>4}  {name:<18}  {email:<25}  {score:>4}")

    return "\n".join(lines)


def main() -> None:
    print(f"format_name('ALICE SMITH')   --> {format_name('ALICE SMITH')!r}")
    print(f"format_name(' bob jones ')   --> {format_name(' bob jones ')!r}")
    print(f"format_name('CHARLIE')       --> {format_name('CHARLIE')!r}")
    print()
    print(f"is_valid_email('a@b.com')    --> {is_valid_email('a@b.com')}")
    print(f"is_valid_email('noatsign')   --> {is_valid_email('noatsign')}")
    print(f"is_valid_email('@nodomain')  --> {is_valid_email('@nodomain')}")
    print()
    print(f"truncate('Hello World', 8)   --> {truncate('Hello World', 8)!r}")
    print(f"truncate('Hi', 10)           --> {truncate('Hi', 10)!r}")
    print()
    print(f"extract_domain('a@ust.com')  --> {extract_domain('a@ust.com')!r}")

    print()
    names = ["Alice Smith", "Bob Jones"]
    emails = ["alice@ust.com", "bob@gmail.com"]
    scores = [92, 55]
    print(build_trainee_table(names, emails, scores))


if __name__ == "__main__":
    main()
