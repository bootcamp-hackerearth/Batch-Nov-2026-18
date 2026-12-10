
def is_empty_input(value: str | None) -> bool:
    """Return True if value is None, empty, or whitespace-only using falsy checks."""
    return not value or not value.strip()


def get_display_name(name: str | None, default: str = "Anonymous") -> str:
    """Return stripped name if non-empty, otherwise default via short-circuit."""
    return (name and name.strip()) or default


def count_passing(scores: list[int], threshold: int = 60) -> int:
    """Count scores >= threshold using boolean arithmetic with sum()."""
    return sum(score >= threshold for score in scores)


def find_trainee(name: str, trainees: list[dict]) -> dict | None:
    """Find a trainee dict by case-insensitive name, or return None."""
    target = name.strip().lower()
    for trainee in trainees:
        if trainee.get("name", "").lower() == target:
            return trainee
    return None


def describe_trainee(name: str, trainees: list[dict]) -> str:
    """Describe a trainee score and PASS/FAIL status using is None check."""
    trainee = find_trainee(name, trainees)
    if trainee is None:
        return f"{name} not found in the batch"
    status = "PASS" if trainee["score"] >= 60 else "FAIL"
    return f"{trainee['name']}: {trainee['score']} ({status})"


if __name__ == "__main__":
    sample_trainees = [
        {"name": "Alice", "score": 92},
        {"name": "Bob", "score": 55},
    ]
    print(is_empty_input("   "))
    print(get_display_name(None))
    print(count_passing([85, 42, 91, 67, 78, 55, 96]))
    print(describe_trainee("alice", sample_trainees))
    print(describe_trainee("charlie", sample_trainees))