def is_empty_input(value: str | None) -> bool:
    """Return True for None, an empty string, or whitespace-only text."""
    return not (value and value.strip())


def get_display_name(name: str | None, default: str = "Anonymous") -> str:
    """Return the stripped name, or ``default`` when the name is empty."""
    return (name and name.strip()) or default


def count_passing(scores: list[int], threshold: int = 60) -> int:
    """Count scores at or above ``threshold`` using sum over a generator."""
    return sum(score >= threshold for score in scores)


def find_trainee(name: str, trainees: list[dict]) -> dict | None:
    """Return the first trainee whose name matches case-insensitively."""
    wanted = name.strip().lower()
    return next(
        (trainee for trainee in trainees if trainee["name"].strip().lower() == wanted),
        None,
    )


def describe_trainee(name: str, trainees: list[dict]) -> str:
    """Describe a trainee, or return a not-found message."""
    trainee = find_trainee(name, trainees)
    return (
        f"{trainee['name']}: {trainee['score']} "
        f"({'PASS' if trainee['score'] >= 60 else 'FAIL'})"
        if trainee is not None
        else f"{name.strip()} not found in the batch"
    )


def main() -> None:
    print(f"is_empty_input(None)     --> {is_empty_input(None)}")
    print(f"is_empty_input('')       --> {is_empty_input('')}")
    print(f"is_empty_input('   ')    --> {is_empty_input('   ')}")
    print(f"is_empty_input('Alice')  --> {is_empty_input('Alice')}")
    print()
    print(f"get_display_name(None)   --> {get_display_name(None)!r}")
    print(f"get_display_name('')     --> {get_display_name('')!r}")
    print(f"get_display_name('Bob')  --> {get_display_name('Bob')!r}")
    print()
    scores = [85, 42, 91, 67, 78, 55, 96]
    print(f"count_passing({scores}) --> {count_passing(scores)}")

    print()
    trainees = [
        {"name": "Alice", "score": 92},
        {"name": "Bob", "score": 55},
    ]
    print(f"find_trainee('alice', trainees)   --> {find_trainee('alice', trainees)}")
    print(f"find_trainee('charlie', trainees) --> {find_trainee('charlie', trainees)}")
    print(
        f"describe_trainee('alice', trainees) --> "
        f"{describe_trainee('alice', trainees)!r}"
    )
    print(
        f"describe_trainee('charlie', trainees) --> "
        f"{describe_trainee('charlie', trainees)!r}"
    )


if __name__ == "__main__":
    main()
