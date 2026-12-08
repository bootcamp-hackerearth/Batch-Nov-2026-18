"""Day 5 Assignment 2: for Loops, range(), enumerate() & zip()."""

from collections.abc import Callable
from typing import Any


def sprint_report(sprint_num: int, tasks: list[str], statuses: list[str]) -> list[str]:
    """Return formatted sprint lines using enumerate(zip(...), start=1).

    Args:
        sprint_num: Sprint number.
        tasks: Task names.
        statuses: Matching task statuses.
    Returns:
        Formatted sprint status lines.
    Raises:
        ValueError: If list lengths differ.
    """
    if len(tasks) != len(statuses):
        raise ValueError('tasks and statuses must have the same length')
    return [
        f'Sprint {sprint_num} · Task {i}: {task} -- [{status.upper()}]'
        for i, (task, status) in enumerate(zip(tasks, statuses), start=1)
    ]


def fibonacci(n: int) -> list[int]:
    """Return the first n Fibonacci numbers using a for loop and range().

    Args:
        n: Number of terms (>= 1).
    Returns:
        List of first n Fibonacci ints.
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
    names: list[Any], scores: list[int] | None = None, key: Callable[[Any], int] | None = None
) -> list[str]:
    """Rank trainees with medals for top 3 (supports dict list + key= stretch).

    Args:
        names: Trainee names (or dicts if scores is None).
        scores: Parallel integer scores, or None for dicts.
        key: Optional score extractor for dicts.
    Returns:
        Formatted leaderboard lines.
    """
    if scores is not None:
        if len(names) != len(scores):
            raise ValueError('names and scores must have the same length')
        pairs = sorted(zip(names, scores), key=lambda p: -p[1])
    else:
        score_fn = key or (lambda t: int(t['score']))
        pairs = sorted(((str(t['name']), score_fn(t)) for t in names), key=lambda p: -p[1])

    medals = {1: '\U0001f947', 2: '\U0001f948', 3: '\U0001f949'}
    return [
        f"  {medals.get(rank, '  ')} Rank {rank}: {name:<10} -- {score:>3} pts"
        for rank, (name, score) in enumerate(pairs, start=1)
    ]


if __name__ == '__main__':
    print(sprint_report(1, ['Git setup', 'Venv config'], ['done', 'done']))
    print('Fib(8):', fibonacci(8))
    print('\n'.join(build_leaderboard(['Alice', 'Bob', 'Charlie', 'Diana'], [78, 92, 85, 61])))
    print('\n'.join(build_leaderboard([{'name': 'Priya', 'score': 91}, {'name': 'Rohan', 'score': 74}], key=lambda t: int(t['score']))))

# Reflection: `range(len(lst))` is necessary when comparing or swapping adjacent items by
# index (e.g. `lst[i] - lst[i - 1]`), where `enumerate()` alone does not look ahead/behind.
