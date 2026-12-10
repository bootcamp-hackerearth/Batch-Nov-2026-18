
from collections import deque


class BatchQueue:
    """FIFO task queue backed by collections.deque."""

    def __init__(self) -> None:
        """Initialise an empty queue."""
        self._store: deque[str] = deque()

    def enqueue(self, task: str) -> None:
        """Add a task to the right end of the queue."""
        self._store.append(task)

    def dequeue(self) -> str:
        """Remove and return the oldest task from the left end."""
        if not self._store:
            raise IndexError("Cannot dequeue from an empty BatchQueue")
        return self._store.popleft()

    def peek(self) -> str:
        """Return the next task without removing it."""
        if not self._store:
            raise IndexError("Cannot peek into an empty BatchQueue")
        return self._store[0]

    def is_empty(self) -> bool:
        """Return True when the queue has no pending tasks."""
        return len(self._store) == 0

    def size(self) -> int:
        """Return the number of tasks currently in the queue."""
        return len(self._store)


def rolling_average(scores: list[int], window: int) -> list[float]:
    """Compute rolling averages using a fixed-length deque(maxlen=window)."""
    if window < 1:
        raise ValueError("window must be >= 1")
    buf: deque[int] = deque(maxlen=window)
    averages: list[float] = []
    for score in scores:
        buf.append(score)
        averages.append(round(sum(buf) / len(buf), 1))
    return averages


# Stretch: Two-deque stack-based undo/redo system
class UndoStack:
    """Undo/redo action history backed by two deques."""

    def __init__(self) -> None:
        """Initialise empty undo and redo stacks."""
        self._undo_stack: deque[str] = deque()
        self._redo_stack: deque[str] = deque()

    def push(self, action: str) -> None:
        """Record a new action and clear redo history."""
        self._undo_stack.append(action)
        self._redo_stack.clear()

    def undo(self) -> str:
        """Undo the most recent action and move it to redo stack."""
        if not self._undo_stack:
            raise IndexError("Nothing to undo")
        action = self._undo_stack.pop()
        self._redo_stack.append(action)
        return action

    def redo(self) -> str:
        """Re-apply the most recently undone action."""
        if not self._redo_stack:
            raise IndexError("Nothing to redo")
        action = self._redo_stack.pop()
        self._undo_stack.append(action)
        return action


# Reflection: deque supports O(1) appends and pops from both ends, whereas
# list.pop(0) and list.insert(0, x) take O(n) time because every remaining item
# must be shifted in memory. In high-throughput queues or large backlogs, repeated
# list.pop(0) calls degrade performance quadratically.


def main() -> None:
    """Demonstrate BatchQueue and rolling_average."""
    queue = BatchQueue()
    for batch in ["Batch 1", "Batch 2", "Batch 3", "Batch 4", "Batch 5"]:
        queue.enqueue(batch)

    print("Next in queue:", queue.peek())
    while not queue.is_empty():
        print("Dequeued:", queue.dequeue())
    print("Queue empty:", queue.is_empty())

    print(
        "Rolling averages:",
        rolling_average([80, 90, 70, 85, 95, 60, 75], 3),
    )


if __name__ == "__main__":
    main()