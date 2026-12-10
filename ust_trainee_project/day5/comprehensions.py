from typing import Any


SAMPLE_TRAINEES: list[dict[str, Any]] = [
    {"name": "priya", "score": 88, "enrolled": True, "city": "Chennai"},
    {"name": "RAHUL", "score": 54, "enrolled": True, "city": "Bangalore"},
    {"name": "Sneha", "score": 91, "enrolled": False, "city": "Chennai"},
    {"name": "arjun", "score": 73, "enrolled": True, "city": "Mumbai"},
    {"name": "MEERA", "score": 47, "enrolled": True, "city": "Chennai"},
]


def transform_trainees(trainees: list[dict[str, Any]]) -> dict[str, Any]:
    """Produce transformed collections from trainee records using comprehensions.

    Args:
        trainees: List of trainee dictionaries.

    Returns:
        Dictionary containing all five required transformed structures.
    """
    # Loop version 1:
    # cleaned_names = []
    # for t in trainees:
    #     cleaned_names.append(t["name"].strip().title())
    cleaned_names = [t["name"].strip().title() for t in trainees]

    # Loop version 2:
    # enrolled_scores = []
    # for t in trainees:
    #     if t["enrolled"]:
    #         enrolled_scores.append(t["score"])
    enrolled_scores = [t["score"] for t in trainees if t["enrolled"]]

    # Loop version 3:
    # passed_lookup = {}
    # for t in trainees:
    #     if t["enrolled"] and t["score"] >= 60:
    #         passed_lookup[t["name"].strip().title()] = t["score"]
    passed_lookup = {
        t["name"].strip().title(): t["score"]
        for t in trainees
        if t["enrolled"] and t["score"] >= 60
    }

    # Loop version 4:
    # enrolled_cities = set()
    # for t in trainees:
    #     if t["enrolled"]:
    #         enrolled_cities.add(t["city"])
    enrolled_cities = {t["city"] for t in trainees if t["enrolled"]}

    # Loop version 5:
    # status_tuples = []
    # for t in trainees:
    #     if t["enrolled"]:
    #         status = "PASS" if t["score"] >= 60 else "FAIL"
    #         status_tuples.append((t["name"].strip().title(), status))
    status_tuples = [
        (
            t["name"].strip().title(),
            "PASS" if t["score"] >= 60 else "FAIL",
        )
        for t in trainees
        if t["enrolled"]
    ]

    return {
        "cleaned_names": cleaned_names,
        "enrolled_scores": enrolled_scores,
        "passed_lookup": passed_lookup,
        "enrolled_cities": enrolled_cities,
        "status_tuples": status_tuples,
    }


def aggregate_enrolled(trainees: list[dict[str, Any]]) -> dict[str, Any]:
    """Compute aggregations over enrolled trainees using generator expressions.

    Args:
        trainees: List of trainee dictionaries.

    Returns:
        Dictionary with total, passed_count, average, all_long_names, and any_high_scorer.
    """
    enrolled_count = sum(1 for t in trainees if t["enrolled"])
    total_score = sum(t["score"] for t in trainees if t["enrolled"])
    passed_count = sum(1 for t in trainees if t["enrolled"] and t["score"] >= 60)
    average_score = (total_score / enrolled_count) if enrolled_count else 0.0
    all_long_names = all(
        len(t["name"].strip()) > 3 for t in trainees if t["enrolled"]
    )
    any_high_scorer = any(
        t["score"] >= 90 for t in trainees if t["enrolled"]
    )

    return {
        "total": total_score,
        "passed_count": passed_count,
        "average": average_score,
        "all_long_names": all_long_names,
        "any_high_scorer": any_high_scorer,
    }


def judgment_examples() -> dict[str, Any]:
    """Demonstrate comprehension vs loop choices for three data tasks.

    Args:
        None.

    Returns:
        Dictionary with results for the three scenarios.
    """
    sentence = "the quick brown fox jumps over the lazy dog"
    # Single filter + uppercase transform fits cleanly on one line.
    long_upper_words = [
        word.upper() for word in sentence.split() if len(word) > 4
    ]

    # Single-pass dict construction with conditional status label.
    outcomes = {
        t["name"].strip().title(): (
            "certificate" if t["score"] >= 60 else "remediation"
        )
        for t in SAMPLE_TRAINEES
        if t["enrolled"]
    }

    data = [
        {"name": "Alice", "modules": ["Git", "Python"]},
        {"name": "Bob", "modules": ["Git", "Agile"]},
    ]
    # Nested loop is clearer than a multi-clause comprehension for paired iteration.
    pairs: list[tuple[str, str]] = []
    for entry in data:
        for module in entry["modules"]:
            pairs.append((entry["name"], module))

    # Stretch comparison: A nested for loop is easier for new readers to follow
    # because each level of iteration and appending is explicit rather than
    # stacked inside a single comprehension expression.

    return {
        "long_upper_words": long_upper_words,
        "outcomes": outcomes,
        "pairs": pairs,
    }


# Reflection: Use a list comprehension when you need a reusable list or len()/indexing
# later; use a generator expression when streaming large data in a single pass
# (such as sum(), any(), or all()) without allocating an intermediate list.


if __name__ == "__main__":
    print(transform_trainees(SAMPLE_TRAINEES))
    print(aggregate_enrolled(SAMPLE_TRAINEES))
    print(judgment_examples())