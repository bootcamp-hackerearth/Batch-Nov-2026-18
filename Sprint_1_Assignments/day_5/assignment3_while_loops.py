import time
from typing import Any, Callable


def collect_scores(batch_name: str) -> list[int]:
    """Prompt for 0-100 scores until the user enters 'done'.

    Args:
        batch_name: Batch name shown in the prompt and summary.

    Returns:
        The valid scores entered, in order.
    """
    scores: list[int] = []
    while True:
        raw = input(f"Enter score for {batch_name} (or 'done'): ").strip()

        if raw.lower() == "done":
            break

        try:
            score = int(raw)
        except ValueError:
            print(f'"{raw}" is not a valid integer.')
            continue

        if not 0 <= score <= 100:
            print(f"{score} is out of range. Enter a value between 0 and 100.")
            continue

        scores.append(score)

    print(f"Collected {len(scores)} scores for {batch_name}.")
    return scores


def classify_and_count(data: list) -> dict:
    """Count numeric items into bands and count skipped entries.

    Args:
        data: Mixed values; non-numbers, ``None``, and negatives are skipped.

    Returns:
        A dict with ``high`` (>= 80), ``medium`` (60-79), ``low`` (< 60),
        and ``skipped`` counts.
    """
    counts = {"high": 0, "medium": 0, "low": 0, "skipped": 0}

    for item in data:
        if item is None or not isinstance(item, (int, float)) or item < 0:
            counts["skipped"] += 1
            continue

        if item >= 80:
            counts["high"] += 1
        elif item >= 60:
            counts["medium"] += 1
        else:
            counts["low"] += 1

    return counts


def retry(
    operation: Callable[[], Any],
    max_attempts: int = 3,
    base_delay: float = 1.0,
) -> Any:
    """Run ``operation`` up to ``max_attempts`` times with exponential backoff.

    Args:
        operation: Zero-argument callable to execute.
        max_attempts: Total attempts before giving up.
        base_delay: Delay before the first retry; it doubles each attempt.

    Returns:
        Whatever ``operation`` returns on its first success.

    Raises:
        ValueError: If ``max_attempts`` is less than 1.
        Exception: The last error from ``operation`` when every attempt fails.
    """
    if max_attempts < 1:
        raise ValueError("max_attempts must be at least 1")

    attempt = 0
    last_error: Exception | None = None

    while attempt < max_attempts:
        attempt += 1
        try:
            result = operation()
        except Exception as exc:
            last_error = exc
            if attempt < max_attempts:
                delay = base_delay * (2 ** (attempt - 1))
                print(f"Attempt {attempt} failed: {exc} - retrying in {delay}s...")
                time.sleep(delay)
            else:
                print(f"Attempt {attempt} failed: {exc}")
        else:
            break
    else:
        raise last_error

    return result


def main() -> None:
    scores = collect_scores("Batch A")
    print(f"Returns: {scores}")

    print()
    data = [95, 72, 45, None, "abc", -5, 88, 60, 59]
    print(f"classify_and_count({data!r})")
    print(f"--> {classify_and_count(data)}")
    print(f"classify_and_count([]) --> {classify_and_count([])}")

    print()
    calls = {"count": 0}

    def flaky() -> str:
        calls["count"] += 1
        if calls["count"] < 3:
            raise RuntimeError(f"boom {calls['count']}")
        return "success"

    print(
        f"retry(flaky, max_attempts=4, base_delay=0.01) --> "
        f"{retry(flaky, 4, 0.01)!r}"
    )

    def always_fails() -> None:
        raise RuntimeError("still broken")

    try:
        retry(always_fails, max_attempts=2, base_delay=0.01)
    except RuntimeError as exc:
        print(f"retry(always_fails, max_attempts=2) --> RuntimeError: {exc}")


if __name__ == "__main__":
    main()
