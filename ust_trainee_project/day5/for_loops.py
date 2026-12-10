from typing import Any, Callable


def sprint_report(sprint_num: int, tasks: list[str], statuses: list[str]) -> list[str]:
    """Build formatted sprint task status lines using enumerate and zip.

    Args:
        sprint_num: Sprint identifier number.
        tasks: List of task names.
        statuses: List of task statuses matching tasks by position.

    Returns:
        Formatted report lines.

    Raises:
        ValueError: If tasks and statuses have different lengths.
    """
    if len(tasks) != len(statuses):
        raise ValueError("tasks and statuses must have the same length")

    lines: list[str] = []
    for task_num, (task_name, status) in enumerate(zip(tasks, statuses), start=1):
        lines.append(
            f"Sprint {sprint_num}. Task {task_num}: {task_name} [{status.upper()}]"
        )
    return lines


def fibonacci(n: int) -> list[int]:
    """Return the first n Fibonacci numbers using a for loop and range().

    Args:
        n: Number of Fibonacci terms to generate (must be >= 1).

    Returns:
        List containing the first n Fibonacci numbers.

    Raises:
        ValueError: If n is less than 1.
    """
    if n < 1:
        raise ValueError(f"n must be >= 1. Got {n}")

    sequence = [0]
    if n == 1:
        return sequence

    sequence.append(1)
    for _ in range(2, n):
        sequence.append(sequence[-1] + sequence[-2])
    return sequence


def build_leaderboard(
    names: list[str],
    scores: list[int],
    key: Callable[[Any], int | float] | None = None,
) -> list[str]:
    """Rank trainees by score descending and format leaderboard lines.

    Args:
        names: Trainee names (or item dicts if using custom key).
        scores: Trainee scores (unused when custom key extracts score from items).
        key: Optional score extractor function for item objects/dicts.

    Returns:
        Formatted leaderboard lines with medals/spacing.

    Raises:
        ValueError: If names and scores differ in length when key is None.
    """
    if key is None:
        if len(names) != len(scores):
            raise ValueError("names and scores must have the same length")
        entries = list(zip(names, scores))
        ranked = sorted(entries, key=lambda pair: pair[1], reverse=True)
    else:
        ranked = sorted(
            ((item.get("name", str(item)), key(item)) for item in names),
            key=lambda pair: pair[1],
            reverse=True,
        )

    lines: list[str] = []
    for rank, (label, score) in enumerate(ranked, start=1):
        if rank == 1:
            badge = "[1st]"
        elif rank == 2:
            badge = "[2nd]"
        elif rank == 3:
            badge = "[3rd]"
        else:
            badge = "    "
        lines.append(f"Rank {rank}: {label} {score} pts {badge}".rstrip())
    return lines


# Reflection: range(len(lst)) is needed when modifying elements by index in-place
# or comparing adjacent elements like lst[i] and lst[i + 1] within one sequence.


if __name__ == "__main__":
    print(sprint_report(1, ["Git setup", "Venv config"], ["done", "done"]))
    print(fibonacci(8))
    print(
        build_leaderboard(
            ["Alice", "Bob", "Charlie", "Diana"], [78, 92, 85, 61]
        )
    )