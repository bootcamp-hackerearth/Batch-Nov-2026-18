def demonstrate_methods() -> None:
    """Demonstrate major mutating and non-mutating list methods."""
    scores = [85, 42, 91, 67, 78, 55, 96]
    print(f"Initial list: {scores}")

    scores.append(88)
    print(f"After append(88): {scores}")

    scores.insert(0, 100)
    print(f"After insert(0, 100): {scores}")

    scores.extend([72, 65])
    print(f"After extend([72, 65]): {scores}")

    scores.remove(42)
    print(f"After remove(42): {scores}")

    last_item = scores.pop()
    print(f"After pop() (removed {last_item}): {scores}")

    first_item = scores.pop(0)
    print(f"After pop(0) (removed {first_item}): {scores}")

    idx_91 = scores.index(91)
    count_85 = scores.count(85)
    print(f"index(91) -> {idx_91}, count(85) -> {count_85}")

    scores_copy = scores.copy()
    scores_copy.clear()
    print(f"Copy after clear(): {scores_copy}")
    print(f"Original list unchanged: {scores}")


def demonstrate_bug_fixes() -> None:
    """Show corrected versions of mutating list method return-value bugs."""
    # Bug A fix (Approach 1: sorted() returns a new sorted list)
    names_1 = ["Charlie", "Alice", "Bob"]
    sorted_names_1 = sorted(names_1)
    print(f"Bug A (sorted): {sorted_names_1}")

    # Bug A fix (Approach 2: list.sort() mutates in place and returns None)
    names_2 = ["Charlie", "Alice", "Bob"]
    names_2.sort()
    print(f"Bug A (sort in-place): {names_2}")

    # Bug B fix: append() mutates in place and returns None; do not assign result
    data = [1, 2, 3]
    data.append(4)
    print(f"Bug B fixed: {data}")

    # Bug C fix: reverse() mutates in place and returns None; do not assign result
    items = [5, 3, 1, 4, 2]
    items.reverse()
    print(f"Bug C fixed: {items}")


# Stretch: timeit comparison of list.insert(0, x) vs deque.appendleft(x)
def benchmark_left_insert(n: int = 100_000) -> float:
    """Return ratio of list.insert(0, x) time to deque.appendleft(x) time."""
    import timeit
    from collections import deque

    list_time = timeit.timeit(
        stmt="lst.insert(0, 1)",
        setup="lst = []",
        number=n,
    )
    deque_time = timeit.timeit(
        stmt="dq.appendleft(1)",
        setup="from collections import deque; dq = deque()",
        number=n,
    )
    return list_time / deque_time


# Reflection: Python designers made mutating list methods return None to clearly
# signal in-place mutation rather than creation of a new object. If append()
# returned the mutated list, developers might assume copy semantics, chain calls
# carelessly, or unintentionally mutate shared references.


if __name__ == "__main__":
    demonstrate_methods()
    demonstrate_bug_fixes()