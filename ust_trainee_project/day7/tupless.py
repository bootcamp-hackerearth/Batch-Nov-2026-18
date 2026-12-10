from collections import namedtuple

TraineeResult = namedtuple("TraineeResult", ["name", "score", "grade", "status"])


def parse_record(raw: str) -> tuple[str, int]:
    """Parse 'Name: Score' string into (name, score) or raise ValueError."""
    if ":" not in raw:
        raise ValueError(f"Invalid record format (missing ':'): {raw!r}")
    parts = raw.split(":")
    if len(parts) != 2:
        raise ValueError(f"Invalid record format (expected 'Name: Score'): {raw!r}")
    name = parts[0].strip()
    score_str = parts[1].strip()
    if not name or not score_str:
        raise ValueError(f"Empty name or score in record: {raw!r}")
    score = int(score_str)
    return name, score


def classify(name: str, score: int) -> TraineeResult:
    """Build a TraineeResult named tuple from name and numeric score."""
    if not 0 <= score <= 100:
        raise ValueError(f"Score must be between 0 and 100. Got {score}")

    if score >= 90:
        grade = "A"
    elif score >= 80:
        grade = "B"
    elif score >= 70:
        grade = "C"
    elif score >= 60:
        grade = "D"
    else:
        grade = "F"

    status = "PASS" if score >= 60 else "FAIL"
    return TraineeResult(name=name, score=score, grade=grade, status=status)


def from_pairs(pairs: list[tuple[str, int]]) -> list[TraineeResult]:
    """Convert a list of (name, score) tuples into TraineeResult instances."""
    return [classify(name, score) for name, score in pairs]


# Stretch: Extended unpacking on results
def unpack_results_sample() -> tuple[int, list[int], int]:
    """Unpack first, middle, and last elements from results in one line."""
    results = [92, 55, 78, 88, 96, 45, 67]
    first, *middle, last = results
    return first, middle, last


# Reflection: Returning a tuple instead of a list signals immutability—that
# (name, score, grade) is a fixed record whose fields should not be mutated in
# place. Additionally, a tuple of hashable elements is itself hashable, allowing
# the record to serve as a dictionary key or set member, whereas a list cannot.


if __name__ == "__main__":
    parsed = parse_record("Alice: 92")
    print("parsed:", parsed)
    res = classify(*parsed)
    print("classify:", res)
    print("from_pairs:", from_pairs([("Alice", 92), ("Bob", 55)]))
    print("extended unpack:", unpack_results_sample())