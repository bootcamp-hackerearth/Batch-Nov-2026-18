"""Day 5 Assignment 3: while Loops, break, continue & Retry Backoff."""

from collections.abc import Callable
import time
from typing import Any, TypeVar
from unittest.mock import patch

T = TypeVar('T')


def collect_scores(batch_name: str) -> list[int]:
    """Prompt until 'done', validating 0-100 integers via while True + continue/break.

    Args:
        batch_name: Batch label shown in prompts.
    Returns:
        List of valid integer scores.
    """
    scores: list[int] = []
    while True:
        raw = input(f"Enter score for {batch_name} (or 'done'): ").strip()
        if raw.lower() == 'done':
            break
        try:
            score = int(raw)
        except ValueError:
            print(f'  {raw!r} is not a valid integer.')
            continue
        if not 0 <= score <= 100:
            print(f'  {score} is out of range (0-100).')
            continue
        scores.append(score)
    print(f'Collected {len(scores)} scores for {batch_name}.')
    return scores


def classify_and_count(data: list[Any]) -> dict[str, int]:
    """Classify numeric values into high/medium/low while counting skipped items.

    Args:
        data: Raw sequence containing numbers and invalid entries.
    Returns:
        Count dictionary for high, medium, low, and skipped.
    """
    counts = {'high': 0, 'medium': 0, 'low': 0, 'skipped': 0}
    for x in data:
        if x is None or isinstance(x, bool) or not isinstance(x, (int, float)) or x < 0:
            counts['skipped'] += 1
            continue
        counts['high' if x >= 80 else 'medium' if x >= 60 else 'low'] += 1
    return counts


def retry(
    operation: Callable[[], T],
    max_attempts: int = 3,
    base_delay: float = 1.0,
    catch: tuple[type[BaseException], ...] = (Exception,),
) -> T:
    """Retry operation with exponential backoff; re-raise last caught error on exhaustion.

    Args:
        operation: Zero-argument callable to run.
        max_attempts: Maximum tries before failing.
        base_delay: Base sleep seconds.
        catch: Tuple of retryable exception types (Stretch).
    Returns:
        Operation result on success.
    """
    attempt = 0
    last_err: BaseException | None = None
    result: T | None = None
    while attempt < max_attempts:
        try:
            result = operation()
            break
        except catch as exc:
            last_err = exc
            delay = base_delay * (2**attempt)
            attempt += 1
            print(f'Attempt {attempt} failed: {exc}. Retrying in {delay:.2f}s...')
            time.sleep(delay)
    else:
        assert last_err is not None
        raise last_err
    return result


if __name__ == '__main__':
    with patch('builtins.input', side_effect=['85', 'abc', '150', '72', 'done']):
        print('Collected:', collect_scores('Batch A'))
    print('Counts:', classify_and_count([90, None, 'bad', -5, 72, 45, True, 80]))

    calls = 0

    def flaky() -> str:
        global calls
        calls += 1
        if calls < 3:
            raise ConnectionError('glitch')
        return 'ok'

    print('Retry:', retry(flaky, base_delay=0.02))

# Reflection: `break` stops the loop immediately (like stopping a search once you find lost
# keys); `continue` skips only the current pass (like tossing junk mail to check the next letter).
