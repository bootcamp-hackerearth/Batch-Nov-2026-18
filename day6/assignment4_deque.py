"""Day 6 Assignment 4: collections.deque Queue, Sliding Window & UndoStack."""

from collections import deque


class BatchQueue:
    """FIFO task queue backed by collections.deque."""

    def __init__(self) -> None:
        self._q: deque[str] = deque()

    def enqueue(self, task: str) -> None:
        self._q.append(task)

    def dequeue(self) -> str:
        if not self._q:
            raise IndexError('Queue is empty')
        return self._q.popleft()

    def peek(self) -> str:
        if not self._q:
            raise IndexError('Queue is empty')
        return self._q[0]

    def is_empty(self) -> bool:
        return not self._q

    def size(self) -> int:
        return len(self._q)


def rolling_average(scores: list[int], window: int) -> list[float]:
    """Compute sliding-window averages rounded to 1 decimal using deque(maxlen=window)."""
    if window < 1:
        raise ValueError('window must be >= 1')
    buf: deque[int] = deque(maxlen=window)
    out: list[float] = []
    for s in scores:
        buf.append(s)
        out.append(round(sum(buf) / len(buf), 1))
    return out


class UndoStack:
    """Stretch: undo/redo history backed by two deque stacks."""

    def __init__(self) -> None:
        self._undo: deque[str] = deque()
        self._redo: deque[str] = deque()

    def push(self, action: str) -> None:
        self._undo.append(action)
        self._redo.clear()

    def undo(self) -> str:
        if not self._undo:
            raise IndexError('Nothing to undo')
        act = self._undo.pop()
        self._redo.append(act)
        return act

    def redo(self) -> str:
        if not self._redo:
            raise IndexError('Nothing to redo')
        act = self._redo.pop()
        self._undo.append(act)
        return act


if __name__ == '__main__':
    q = BatchQueue()
    for job in ('Batch-1', 'Batch-2', 'Batch-3', 'Batch-4', 'Batch-5'):
        q.enqueue(job)
    print('Size:', q.size(), '| Peek:', q.peek())
    print('Dequeued:', [q.dequeue() for _ in range(q.size())], '| Empty:', q.is_empty())
    print('Rolling avg:', rolling_average([80, 90, 70, 85, 95, 60, 75], 3))

    ed = UndoStack(); ed.push('type A'); ed.push('type B')
    print('Undo ->', ed.undo(), '| Redo ->', ed.redo())

# Reflection: `list.pop(0)` shifts every remaining element in memory (O(n)), hurting queues
# handling thousands of jobs per second; `deque.popleft()` pops from either end in O(1).
