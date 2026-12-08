"""Day 6 Assignment 1: List Mutation Methods, None Trap, and deque Timing."""

from collections import deque
import timeit


def demonstrate_methods() -> None:
    """Demonstrate major mutating and inspection list methods in sequence."""
    scores = [85, 42, 91, 67, 78, 55, 96]
    print('Initial       :', scores)

    scores.append(88)
    print('append(88)    :', scores)

    scores.insert(0, 100)
    print('insert(0, 100):', scores)

    scores.extend([72, 65])
    print('extend([72,65]):', scores)

    scores.remove(42)
    print('remove(42)    :', scores)

    last = scores.pop()
    print(f'pop() -> {last}   :', scores)

    first = scores.pop(0)
    print(f'pop(0) -> {first} :', scores)

    print('index(91)     :', scores.index(91))
    print('count(88)     :', scores.count(88))

    copy_scores = scores.copy()
    copy_scores.clear()
    print('copy cleared  :', copy_scores, '| original intact:', scores)


def fix_mutation_bugs() -> None:
    """Fix the three common 'assigning None from mutating method' bugs."""
    # Bug A fixed two ways:
    names = ['Charlie', 'Alice', 'Bob']
    sorted_names_1 = sorted(names)  # Approach 1: sorted() returns a NEW sorted list
    sorted_names_2 = names.copy()
    sorted_names_2.sort()  # Approach 2: copy then sort() in place (never assign sort())
    print('Fixed Bug A ->', sorted_names_1, '| copy+sort ->', sorted_names_2)

    # Bug B fixed: append() mutates in place and returns None
    data = [1, 2, 3]
    data.append(4)
    print('Fixed Bug B ->', data)

    # Bug C fixed: reverse() mutates in place and returns None
    items = [5, 3, 1, 4, 2]
    items.reverse()
    print('Fixed Bug C ->', items)


def time_left_inserts(n: int = 100_000) -> None:
    """Stretch: benchmark list.insert(0, x) vs deque.appendleft(x) for 100,000 items."""
    def list_left() -> None:
        lst: list[int] = []
        for i in range(n):
            lst.insert(0, i)

    def deque_left() -> None:
        dq: deque[int] = deque()
        for i in range(n):
            dq.appendleft(i)

    list_time = timeit.timeit(list_left, number=1)
    deque_time = timeit.timeit(deque_left, number=1)
    ratio = list_time / deque_time if deque_time > 0 else 0.0
    print(
        f'100k left inserts -> list.insert(0): {list_time:.4f}s | '
        f'deque.appendleft: {deque_time:.4f}s | ratio: {ratio:.1f}x faster with deque'
    )


def main() -> None:
    """Run all Day 6 Assignment 1 demonstrations."""
    demonstrate_methods()
    print()
    fix_mutation_bugs()
    print()
    time_left_inserts()


if __name__ == '__main__':
    main()

# Reflection:
# Python's mutating list methods return `None` deliberately to signal "this modified the list
# in place rather than creating a new list." If `append()` returned the list, chaining or
# writing `b = a.append(x)` would mislead callers into thinking `b` was a new copy when `a`
# itself was silently mutated.
