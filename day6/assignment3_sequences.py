"""Day 6 Assignment 3: Shallow vs Deep Copy & Iteration Patterns."""

import copy


def demonstrate_copying() -> None:
    """Compare alias, shallow copy, and deep copy when mutating a nested list."""
    matrix = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
    b = matrix  # alias -> shares outer & inner lists
    c = matrix.copy()  # shallow copy -> new outer list, shared inner rows
    d = copy.deepcopy(matrix)  # deep copy -> independent outer & inner lists

    matrix[0][0] = 99
    print('matrix:', matrix, '| alias:', b)
    print('shallow:', c, '| deep:', d)


def safe_process(records: list[list[int]]) -> list[list[int]]:
    """Deep-copy records, sort each inner list, and leave input unchanged."""
    cloned = copy.deepcopy(records)
    for row in cloned:
        row.sort()
    return cloned


def ranked_pairs(names: list[str], scores: list[int]) -> list[str]:
    """Pair names and scores using zip() and 1-based enumerate()."""
    if len(names) != len(scores):
        raise ValueError('names and scores must have the same length')
    return [f'{i}. {n}: {s}' for i, (n, s) in enumerate(zip(names, scores), 1)]


def check_batch(scores: list[int]) -> dict[str, bool]:
    """Check batch thresholds with any() and all() (no explicit loops)."""
    return {
        'any_distinction': any(s >= 90 for s in scores),
        'all_pass': all(s >= 60 for s in scores),
        'all_above_40': all(s > 40 for s in scores),
    }


def flatten(matrix: list[list[int]]) -> list[int]:
    """Flatten a 2D matrix into 1D in one nested list comprehension."""
    return [cell for row in matrix for cell in row]


if __name__ == '__main__':
    demonstrate_copying()
    orig = [[3, 1, 2], [9, 5, 7]]
    print('safe_process:', safe_process(orig), '| orig:', orig)
    print('ranked_pairs:', ranked_pairs(['Alice', 'Bob', 'Charlie'], [92, 55, 78]))
    print('check_batch :', check_batch([85, 92, 67, 78, 96, 55]))
    print('flatten     :', flatten([[1, 2, 3], [4, 5, 6], [7, 8, 9]]))

# Reflection: Shallow copies only copy outer references, so nested mutables share inner state;
# use `copy.deepcopy()` whenever inner lists or dicts must stay isolated from the caller's data.
