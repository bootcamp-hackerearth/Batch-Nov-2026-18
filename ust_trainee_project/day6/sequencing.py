
import copy
from typing import Any


def demonstrate_copies() -> None:
    """Demonstrate aliasing, shallow copy, and deep copy on a nested matrix."""
    matrix = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
    alias = matrix
    shallow = matrix.copy()
    deep = copy.deepcopy(matrix)

    matrix[0][0] = 99
    # matrix, alias, and shallow share inner list references so all show 99;
    # deep has independent inner lists so deep[0][0] stays 1.
    print(f"matrix : {matrix}")
    print(f"alias  : {alias}")
    print(f"shallow: {shallow}")
    print(f"deep   : {deep}")


def safe_process(records: list[list[Any]]) -> list[list[Any]]:
    """Deep-copy a nested list, sort each inner list, and return the copy."""
    cloned = copy.deepcopy(records)
    for inner in cloned:
        inner.sort()
    return cloned


def ranked_pairs(names: list[str], scores: list[int]) -> list[str]:
    """Pair names and scores with 1-based ranks using zip() and enumerate()."""
    if len(names) != len(scores):
        raise ValueError("names and scores must have the same length")
    return [
        f"{rank}. {name}: {score}"
        for rank, (name, score) in enumerate(zip(names, scores), start=1)
    ]


def check_batch(scores: list[int]) -> dict[str, bool]:
    """Evaluate batch score predicates using any() and all() generator expressions."""
    return {
        "any_distinction": any(s >= 90 for s in scores),
        "all_pass": all(s >= 60 for s in scores),
        "all_above_40": all(s > 40 for s in scores),
    }


def flatten(matrix: list[list[Any]]) -> list[Any]:
    """Flatten a 2D matrix into a 1D list using a nested list comprehension."""
    return [item for row in matrix for item in row]


if __name__ == "__main__":
    demonstrate_copies()
    raw = [[3, 1, 2], [9, 7, 8]]
    print("safe_process:", safe_process(raw), "original:", raw)
    print(ranked_pairs(["Alice", "Bob", "Charlie"], [92, 55, 78]))
    print(check_batch([85, 92, 67, 78, 96, 55]))
    print(flatten([[1, 2, 3], [4, 5, 6], [7, 8, 9]]))