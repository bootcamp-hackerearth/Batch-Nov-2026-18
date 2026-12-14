import copy


def demonstrate_copies() -> None:
    """Show how aliasing, shallow copies, and deep copies differ."""
    matrix = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
    b = matrix  # alias: another name for the same outer list
    c = matrix.copy()  # shallow copy: new outer list, same inner lists
    d = copy.deepcopy(matrix)  # deep copy: new outer list and new inner lists

    matrix[0][0] = 99

    # matrix and b are the same object, so both show the nested write.
    # c has its own outer list but still shares the inner lists, so the write
    # leaks into c too. d copied every level, so it keeps the original 1.
    print(f"matrix            -> {matrix}")
    print(f"b (alias)         -> {b}")
    print(f"c (shallow copy)  -> {c}")
    print(f"d (deep copy)     -> {d}")


def safe_process(records: list[list]) -> list[list]:
    """Sort each inner list on a deep copy, leaving ``records`` untouched."""
    processed = copy.deepcopy(records)
    for inner in processed:
        inner.sort()
    return processed


def ranked_pairs(names: list[str], scores: list[int]) -> list[str]:
    """Return numbered ``"N. Name: score"`` strings paired by position.

    Raises:
        ValueError: If ``names`` and ``scores`` differ in length.
    """
    if len(names) != len(scores):
        raise ValueError("names and scores must have the same length")

    return [
        f"{rank}. {name}: {score}"
        for rank, (name, score) in enumerate(zip(names, scores), start=1)
    ]


def check_batch(scores: list[int]) -> dict:
    """Summarise a batch using any()/all() over generator expressions."""
    return {
        "any_distinction": any(score >= 90 for score in scores),
        "all_pass": all(score >= 60 for score in scores),
        "all_above_40": all(score >= 40 for score in scores),
    }


def flatten(matrix: list[list]) -> list:
    """Flatten a 2D list into a 1D list with a nested comprehension."""
    return [item for row in matrix for item in row]


def main() -> None:
    demonstrate_copies()

    print()
    original = [[3, 1, 2], [9, 8, 7]]
    result = safe_process(original)
    print(f"original          -> {original}")
    print(f"safe_process()    -> {result}")
    print(f"original unchanged: {original == [[3, 1, 2], [9, 8, 7]]}")

    print()
    names = ["Alice", "Bob", "Charlie"]
    scores = [92, 55, 78]
    print(f"ranked_pairs({names!r}, {scores!r})")
    print(f"--> {ranked_pairs(names, scores)}")

    print()
    batch = [85, 92, 67, 78, 96, 55]
    print(f"check_batch({batch})")
    print(f"--> {check_batch(batch)}")

    print()
    grid = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
    print(f"flatten({grid})")
    print(f"--> {flatten(grid)}")


if __name__ == "__main__":
    main()
