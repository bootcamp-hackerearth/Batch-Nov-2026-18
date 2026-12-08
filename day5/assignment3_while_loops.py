"""Day 5 Assignment 3: while Loops, break, continue, and Retry Backoff."""

from collections.abc import Callable
import time
from typing import Any, TypeVar
from unittest.mock import patch

T = TypeVar('T')


def collect_scores(batch_name: str) -> list[int]:
    """Prompt interactively for 0-100 integer scores until 'done' is entered.

    Args:
        batch_name: Name of the batch shown in prompts and summary.

    Returns:
        List of validated integer scores.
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
            print(f'  {score} is out of range. Enter a value between 0 and 100.')
            continue
        scores.append(score)

    print(f'Collected {len(scores)} scores for {batch_name}.')
    return scores


def classify_and_count(data: list[Any]) -> dict[str, int]:
    """Classify numeric scores while skipping None, non-numbers, and negatives.

    Args:
        data: Mixed raw input sequence.

    Returns:
        Dict with counts for 'high', 'medium', 'low', and 'skipped'.
    """
    counts = {'high': 0, 'medium': 0, 'low': 0, 'skipped': 0}
    for item in data:
        if item is None or isinstance(item, bool) or not isinstance(item, (int, float)) or item < 0:
            counts['skipped'] += 1
            continue
        if item >= 80:
            counts['high'] += 1
        elif item >= 60:
            counts['medium'] += 1
        else:
            counts['low'] += 1
    return counts


def retry(
    operation: Callable[[], T],
    max_attempts: int = 3,
    base_delay: float = 1.0,
    catch: tuple[type[BaseException], ...] = (Exception,),
) -> T:
    """Call operation up to max_attempts times with exponential backoff on caught errors.

    Args:
        operation: Zero-argument callable to execute.
        max_attempts: Maximum attempts before re-raising the last failure.
        base_delay: Base delay multiplier in seconds.
        catch: Tuple of exception types to catch and retry (Stretch).

    Returns:
        Return value from the first successful call.

    Raises:
        Exception: Re-raises the last caught error if all attempts fail, or uncaught errors immediately.
    """
    attempt = 0
    last_error: BaseException | None = None
    while attempt < max_attempts:
        try:
            result = operation()
            break
        except catch as exc:
            last_error = exc
            delay = base_delay * (2**attempt)
            attempt += 1
            print(f'Attempt {attempt} failed: {exc}. Retrying in {delay:.2f}s...')
            time.sleep(delay)
    else:
        assert last_error is not None
        raise last_error
    return result


def main() -> None:
    """Run all Day 5 Assignment 3 demonstrations."""
    with patch('builtins.input', side_effect=['85', 'abc', '150', '72', 'done']):
        collected = collect_scores('Batch A')
        print('Collected list ->', collected)

    print(
        'classify_and_count ->',
        classify_and_count([90, None, 'bad', -5, 72, 45, True, 80]),
    )

    state = {'calls': 0}

    def flaky_job() -> str:
        state['calls'] += 1
        if state['calls'] < 3:
            raise ConnectionError('temporary glitch')
        return 'ok'

    print('retry(flaky_job) ->', retry(flaky_job, max_attempts=3, base_delay=0.02))


if __name__ == '__main__':
    main()

# Reflection:
# `break` exits the entire loop immediately, while `continue` skips only the remainder of the
# current iteration and starts the next one.
# Real-world analogies: `break` is like stopping a search through a drawer the moment you find
# your lost keys; `continue` is like checking incoming mail and tossing junk flyers aside
# while moving on to inspect the next envelope.
