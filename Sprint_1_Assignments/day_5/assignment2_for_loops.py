def sprint_report(sprint_num: int, tasks: list[str], statuses: list[str]) -> list[str]:
    """Build one formatted report line per task in a sprint.

    Args:
        sprint_num: Sprint number used in every line.
        tasks: Task names, in order.
        statuses: Status for each task, parallel to ``tasks``.

    Returns:
        A list of lines like ``"Sprint 1 - Task 1: Git setup -- DONE"``.

    Raises:
        ValueError: If ``tasks`` and ``statuses`` differ in length.
    """
    if len(tasks) != len(statuses):
        raise ValueError("tasks and statuses must have the same length")

    lines: list[str] = []
    for number, (task, status) in enumerate(zip(tasks, statuses), start=1):
        lines.append(f"Sprint {sprint_num} - Task {number}: {task} -- {status.upper()}")
    return lines


def fibonacci(n: int) -> list[int]:
    """Return the first ``n`` Fibonacci numbers, starting with 0 and 1.

    Args:
        n: How many terms to generate; must be at least 1.

    Returns:
        A list of the first ``n`` Fibonacci numbers.

    Raises:
        ValueError: If ``n`` is less than 1.
    """
    if n < 1:
        raise ValueError("n must be at least 1")

    sequence: list[int] = []
    current, following = 0, 1
    for _ in range(n):
        sequence.append(current)
        current, following = following, current + following
    return sequence


def build_leaderboard(names: list[str], scores: list[int]) -> list[str]:
    """Rank trainees by score and render aligned leaderboard lines.

    Args:
        names: Trainee names.
        scores: Scores parallel to ``names``.

    Returns:
        Lines sorted by score descending, with medals for the top three.
    """
    ordered = sorted(zip(names, scores), key=lambda pair: pair[1], reverse=True)

    lines: list[str] = []
    for rank, (name, score) in enumerate(ordered, start=1):
        if rank == 1:
            medal = "🥇"
        elif rank == 2:
            medal = "🥈"
        elif rank == 3:
            medal = "🥉"
        else:
            medal = "    "
        lines.append(f"Rank {rank}: {name} -- {score} pts, {medal}")
    return lines


def main() -> None:
    tasks = ["Git setup", "Venv config"]
    statuses = ["done", "done"]
    print(f"sprint_report(1, {tasks!r}, {statuses!r})")
    print(f"--> {sprint_report(1, tasks, statuses)}")

    print()
    print(f"fibonacci(1) --> {fibonacci(1)}")
    print(f"fibonacci(5) --> {fibonacci(5)}")
    print(f"fibonacci(8) --> {fibonacci(8)}")

    print()
    names = ["Alice", "Bob", "Charlie", "Diana"]
    scores = [78, 92, 85, 61]
    print(f"build_leaderboard({names!r}, {scores!r})")
    print("--> [")
    for line in build_leaderboard(names, scores):
        print(f"  {line},")
    print("]")


if __name__ == "__main__":
    main()
