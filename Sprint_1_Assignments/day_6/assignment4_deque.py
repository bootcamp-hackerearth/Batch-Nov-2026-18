from collections import deque


class BatchQueue:
    """FIFO task queue for batch jobs, backed by collections.deque."""

    def __init__(self) -> None:
        """Create an empty queue."""
        self._tasks: deque[str] = deque()

    def enqueue(self, task: str) -> None:
        """Add ``task`` to the back of the queue."""
        self._tasks.append(task)

    def dequeue(self) -> str:
        """Remove and return the task at the front.

        Raises:
            IndexError: If the queue is empty.
        """
        if not self._tasks:
            raise IndexError("dequeue from an empty queue")
        return self._tasks.popleft()

    def peek(self) -> str:
        """Return the front task without removing it.

        Raises:
            IndexError: If the queue is empty.
        """
        if not self._tasks:
            raise IndexError("peek at an empty queue")
        return self._tasks[0]

    def is_empty(self) -> bool:
        """Return True when no tasks are queued."""
        return not self._tasks

    def size(self) -> int:
        """Return the number of queued tasks."""
        return len(self._tasks)


def rolling_average(scores: list[int], window: int) -> list[float]:
    """Return a rolling average for each score using a bounded deque.

    The first ``window - 1`` results average only the scores seen so far.

    Args:
        scores: Scores in arrival order.
        window: Maximum number of recent scores to average; must be >= 1.

    Returns:
        One average per input score, rounded to one decimal place.

    Raises:
        ValueError: If ``window`` is less than 1.
    """
    if window < 1:
        raise ValueError("window must be at least 1")

    recent: deque[int] = deque(maxlen=window)
    averages: list[float] = []
    for score in scores:
        recent.append(score)
        averages.append(round(sum(recent) / len(recent), 1))
    return averages


def main() -> None:
    queue = BatchQueue()

    batches = ["Batch A", "Batch B", "Batch C", "Batch D", "Batch E"]
    for batch in batches:
        queue.enqueue(batch)

    print(f"enqueued: {batches}")
    print(f"peek()   -> {queue.peek()}")
    print(f"size()   -> {queue.size()}")

    while not queue.is_empty():
        print(f"dequeue() -> {queue.dequeue()}")

    print(f"is_empty() -> {queue.is_empty()}")

    print()
    scores = [80, 90, 70, 85, 95, 60, 75]
    print(f"rolling_average({scores}, 3)")
    print(f"--> {rolling_average(scores, 3)}")


if __name__ == "__main__":
    main()
