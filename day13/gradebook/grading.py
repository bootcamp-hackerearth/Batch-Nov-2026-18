from gradebook.parsing import PASS_MARK


def grade(score: int) -> str:
    """Turn a score into a letter grade."""
    if score >= 90:
        return 'A'
    if score >= 80:
        return 'B'
    if score >= 70:
        return 'C'
    if score >= PASS_MARK:
        return 'D'
    return 'F'


def passing(records: list[tuple[str, int]]) -> list[tuple[str, int]]:
    """Keep only records that meet PASS_MARK."""
    return [(name, score) for name, score in records if score >= PASS_MARK]


# Running `python -m gradebook.grading` runs this block.
# Importing it from another file skips it because __name__ is 'gradebook.grading'.
if __name__ == '__main__':
    sample = [('Alice', 92), ('Bob', 55)]
    print([(name, grade(score)) for name, score in sample])
    print('Passing:', passing(sample))
