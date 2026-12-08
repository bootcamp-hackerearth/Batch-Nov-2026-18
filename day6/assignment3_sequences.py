"""Day 6 Assignment 3: Shallow vs Deep Copy and Sequence Iteration Patterns."""

import copy


def demonstrate_copying() -> None:
    """Show alias vs shallow copy vs deep copy when mutating a nested list."""
    matrix = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
    b = matrix  # alias: same outer list
    c = matrix.copy()  # shallow copy: new outer list, shared inner rows
    d = copy.deepcopy(matrix)  # deep copy: fully independent inner rows

    matrix[0][0] = 99
    print('matrix (mutated) ->', matrix)
    print('b (alias)        ->', b)
    print('c (shallow copy) ->', c)
    print('d (deep copy)    ->', d)
    # Explanation:
    # - `b` sees 99 because `b` and `matrix` point to the exact same outer list object.
    # - `c` ALSO sees 99 because `matrix.copy()` only copied references to the inner row lists.
    # - `d` stays unchanged (1) because `copy.deepcopy()` cloned every inner list too.


def safe_process(records: list[list[int]]) -> list[list[int]]:
    """Deep-copy a nested list, sort each inner list, and return without mutating input.

    Args:
        records: Nested list of integer lists.

    Returns:
        New nested list with each inner list sorted.
    """
    cloned = copy.deepcopy(records)
    for row in cloned:
        row.sort()
    return cloned


def ranked_pairs(names: list[str], scores: list[int]) -> list[str]:
    """Pair names and scores with zip() and number from 1 with enumerate().

    Args:
        names: Ordered trainee names.
        scores: Matching trainee scores.

    Returns:
        Formatted ranked strings such as '1. Alice: 92'.

    Raises:
        ValueError: If names and scores differ in length.
    """
    if len(names) != len(scores):
        raise ValueError('names and scores must have the same length')
    return [
        f'{rank}. {name}: {score}'
        for rank, (name, score) in enumerate(zip(names, scores), start=1)
    ]


def check_batch(scores: list[int]) -> dict[str, bool]:
    """Run short-circuit batch checks using any() and all() over generator expressions.

    Args:
        scores: List of integer scores.

    Returns:
        Dict with keys 'any_distinction', 'all_pass', and 'all_above_40'.
    """
    return {
        'any_distinction': any(s >= 90 for s in scores),
        'all_pass': all(s >= 60 for s in scores),
        'all_above_40': all(s > 40 for s in scores),
    }


def flatten(matrix: list[list[int]]) -> list[int]:
    """Flatten a 2D list into a 1D list using a single nested list comprehension.

    Args:
        matrix: 2D list of integer rows.

    Returns:
        Flattened 1D list.
    """
    return [item for row in matrix for item in row]


def main() -> None:
    """Run all Day 6 Assignment 3 demonstrations."""
    demonstrate_copying()

    original = [[3, 1, 2], [9, 5, 7]]
    processed = safe_process(original)
    print('\nsafe_process ->', processed, '| original intact:', original)

    print('ranked_pairs ->', ranked_pairs(['Alice', 'Bob', 'Charlie'], [92, 55, 78]))
    print('check_batch ->', check_batch([85, 92, 67, 78, 96, 55]))
    print('flatten ->', flatten([[1, 2, 3], [4, 5, 6], [7, 8, 9]]))


if __name__ == '__main__':
    main()

# Reflection:
# Shallow copies (`lst.copy()`) are safe only when every element inside the list is immutable
# (ints, strings, tuples). Whenever a collection contains nested mutable objects (lists of lists
# or lists of dicts), `copy.deepcopy()` is needed so mutating a nested element inside the copy
# cannot corrupt the caller's original structure.
