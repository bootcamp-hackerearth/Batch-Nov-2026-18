"""Day 6 Assignment 4: collections.deque Queue, Sliding Window, and UndoStack."""

from collections import deque


class BatchQueue:
    """Simple FIFO batch task queue backed by collections.deque."""

    def __init__(self) -> None:
        self._items: deque[str] = deque()

    def enqueue(self, task: str) -> None:
        """Add a task to the back of the queue."""
        self._items.append(task)

    def dequeue(self) -> str:
        """Remove and return the front task; raise IndexError when empty."""
        if self.is_empty():
            raise IndexError('cannot dequeue from an empty BatchQueue')
        return self._items.popleft()

    def peek(self) -> str:
        """Return the front task without removing it; raise IndexError when empty."""
        if self.is_empty():
            raise IndexError('cannot peek an empty BatchQueue')
        return self._items[0]

    def is_empty(self) -> bool:
        """Return True when the queue contains no tasks."""
        return len(self._items) == 0

    def size(self) -> int:
        """Return the current number of queued tasks."""
        return len(self._items)


def rolling_average(scores: list[int], window: int) -> list[float]:
    """Compute sliding-window averages using deque(maxlen=window).

    Args:
        scores: Stream of integer scores.
        window: Maximum window size (>= 1).

    Returns:
        List of rolling averages rounded to 1 decimal place.

    Raises:
        ValueError: If window < 1.
    """
    if window < 1:
        raise ValueError(f'window must be >= 1, got {window}')
    buf: deque[int] = deque(maxlen=window)
    averages: list[float] = []
    for score in scores:
        buf.append(score)
        averages.append(round(sum(buf) / len(buf), 1))
    return averages


class UndoStack:
    """Stretch: stack-based undo/redo manager built from two deques."""

    def __init__(self) -> None:
        self._undo: deque[str] = deque()
        self._redo: deque[str] = deque()

    def push(self, action: str) -> None:
        """Record a new action and clear any stale redo history."""
        self._undo.append(action)
        self._redo.clear()

    def undo(self) -> str:
        """Undo the most recent action and move it onto the redo stack."""
        if not self._undo:
            raise IndexError('nothing to undo')
        action = self._undo.pop()
        self._redo.append(action)
        return action

    def redo(self) -> str:
        """Re-apply the most recently undone action."""
        if not self._redo:
            raise IndexError('nothing to redo')
        action = self._redo.pop()
        self._undo.append(action)
        return action


def main() -> None:
    """Run all Day 6 Assignment 4 demonstrations."""
    queue = BatchQueue()
    for name in ('Batch-1', 'Batch-2', 'Batch-3', 'Batch-4', 'Batch-5'):
        queue.enqueue(name)

    print('Queue size:', queue.size(), '| Peek:', queue.peek())
    while not queue.is_empty():
        print('Dequeued:', queue.dequeue())
    print('Queue empty now?:', queue.is_empty())

    print('\nrolling_average ->', rolling_average([80, 90, 70, 85, 95, 60, 75], 3))

    editor = UndoStack()
    editor.push('type A')
    editor.push('type B')
    print('Undo ->', editor.undo(), '| Redo ->', editor.redo())


if __name__ == '__main__':
    main()

# Reflection:
# A Python `list` shifts every remaining element in memory on `pop(0)` or `insert(0, x)` (`O(n)`),
# whereas `collections.deque` uses linked blocks so both ends operate in `O(1)`. Using `list.pop(0)`
# becomes a measurable bottleneck on large queues (tens of thousands of jobs per second or high-
# throughput background workers).
