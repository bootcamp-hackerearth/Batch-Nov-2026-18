"""Day 6 Assignment 1: List Methods, None Trap & deque Benchmark."""

from collections import deque
import timeit


def demonstrate_methods() -> None:
    """Run all core list methods with short state prints."""
    scores = [85, 42, 91, 67, 78, 55, 96]
    scores.append(88); print('append(88)    :', scores)
    scores.insert(0, 100); print('insert(0,100) :', scores)
    scores.extend([72, 65]); print('extend([72,65]):', scores)
    scores.remove(42); print('remove(42)    :', scores)
    print('pop() ->', scores.pop(), '|', scores)
    print('pop(0) ->', scores.pop(0), '|', scores)
    print('index(91):', scores.index(91), '| count(88):', scores.count(88))

    copy_scores = scores.copy()
    copy_scores.clear()
    print('cleared copy:', copy_scores, '| original:', scores)


def fix_mutation_bugs() -> None:
    """Fix assigning None from sort(), append(), and reverse()."""
    names = ['Charlie', 'Alice', 'Bob']
    sorted_1 = sorted(names)  # Way 1: sorted() returns a new list
    sorted_2 = names.copy()
    sorted_2.sort()  # Way 2: sort() mutates in place (never assign its result)

    data = [1, 2, 3]; data.append(4)
    items = [5, 3, 1, 4, 2]; items.reverse()
    print('Fixed ->', sorted_1, sorted_2, data, items)


def time_left_inserts(n: int = 100_000) -> None:
    """Stretch: compare list.insert(0, x) vs deque.appendleft(x) over 100k items."""
    def with_list() -> None:
        lst: list[int] = []
        for i in range(n):
            lst.insert(0, i)

    def with_deque() -> None:
        dq: deque[int] = deque()
        for i in range(n):
            dq.appendleft(i)

    t_list = timeit.timeit(with_list, number=1)
    t_dq = timeit.timeit(with_deque, number=1)
    print(f'100k inserts -> list: {t_list:.4f}s | deque: {t_dq:.4f}s ({t_list / t_dq:.1f}x faster)')


if __name__ == '__main__':
    demonstrate_methods()
    fix_mutation_bugs()
    time_left_inserts()

# Reflection: Mutating list methods return None to emphasize in-place change; returning the list
# would trick callers into thinking `b = a.append(x)` made a separate copy when `a` itself changed.
