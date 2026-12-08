"""Day 5 Assignment 2: for Loops, range(), enumerate(), and zip()."""

from collections.abc import Callable
from typing import Any


def sprint_report(sprint_num: int, tasks: list[str], statuses: list[str]) -> list[str]:
    """Format sprint task progress lines using enumerate(zip(...), start=1).

    Args:
        sprint_num: Sprint number shown in each line.
        tasks: Ordered list of task titles.
        statuses: Matching status labels.

    Returns:
        Formatted sprint status lines.

    Raises:
        ValueError: If tasks and statuses differ in length.
    """
    if len(tasks) != len(statuses):
        raise ValueError('tasks and statuses must have the same length')

    lines: list[str] = []
    for idx, (task, status) in enumerate(zip(tasks, statuses), start=1):
        lines.append(f'Sprint {sprint_num} · Task {idx}: {task} -- [{status.upper()}]')
    return lines


def fibonacci(n: int) -> list[int]:
    """Generate the first n Fibonacci numbers iteratively using range().

    Args:
        n: Number of Fibonacci terms to return (must be >= 1).

    Returns:
        List containing the first n Fibonacci integers.

    Raises:
        ValueError: If n < 1.
    """
    if n < 1:
        raise ValueError(f'n must be >= 1, got {n}')
    if n == 1:
        return [0]

    seq = [0, 1]
    for _ in range(2, n):
        seq.append(seq[-1] + seq[-2])
    return seq


def build_leaderboard(
    names: list[Any],
    scores: list[int] | None = None,
    key: Callable[[Any], int] | None = None,
) -> list[str]:
    """Build ranked leaderboard lines with medals for top 3.

    Supports either parallel `(names, scores)` lists or a list of dicts with `key=` (Stretch).

    Args:
        names: Trainee names (or list of trainee dicts when scores is None).
        scores: Parallel integer scores, or None when passing dicts + key.
        key: Optional score extractor callable for ranking dicts.

    Returns:
        Formatted leaderboard strings.

    Raises:
        ValueError: If parallel list lengths differ or dicts lack key/score.
    """
    if scores is not None:
        if len(names) != len(scores):
            raise ValueError('names and scores must have the same length')
        pairs = sorted(zip(names, scores), key=lambda p: -p[1])
    else:
        score_fn = key if key is not None else (lambda t: int(t['score']))
        pairs = sorted(
            ((str(item['name']), score_fn(item)) for item in names),
            key=lambda p: -p[1],
        )

    lines: list[str] = []
    for rank, (name, score) in enumerate(pairs, start=1):
        if rank == 1:
            badge = '\U0001f947'
        elif rank == 2:
            badge = '\U0001f948'
        elif rank == 3:
            badge = '\U0001f949'
        else:
            badge = '    '
        lines.append(f'  {badge} Rank {rank}: {name:<10} -- {score:>3} pts')
    return lines


def main() -> None:
    """Run all Day 5 Assignment 2 demonstrations."""
    print(sprint_report(1, ['Git setup', 'Venv config'], ['done', 'done']))
    print('fibonacci(1) ->', fibonacci(1))
    print('fibonacci(5) ->', fibonacci(5))
    print('fibonacci(8) ->', fibonacci(8))
    print('\nLeaderboard (parallel lists):')
    for line in build_leaderboard(['Alice', 'Bob', 'Charlie', 'Diana'], [78, 92, 85, 61]):
        print(line)

    # Stretch: ranking a list of dicts via custom key function
    trainee_dicts = [
        {'name': 'Priya', 'score': 91},
        {'name': 'Rohan', 'score': 74},
        {'name': 'Meera', 'score': 86},
    ]
    print('\nLeaderboard (dicts + key=):')
    for line in build_leaderboard(trainee_dicts, key=lambda t: int(t['score'])):
        print(line)


if __name__ == '__main__':
    main()

# Reflection:
# `range(len(lst))` is genuinely needed when an algorithm must compare or combine adjacent
# positions by index — such as computing step-to-step changes `lst[i] - lst[i - 1]` or
# swapping two positions `lst[i], lst[i + 1]` in place — where `enumerate()` alone does not
# give direct lookahead/lookbehind indexing cleanly.
