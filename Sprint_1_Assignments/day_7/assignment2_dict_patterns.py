TRAINEES: dict[str, dict] = {
    "T001": {
        "name": "Priya",
        "dept": "Python",
        "scores": {"week1": 88, "week2": 92, "week3": 78},
    },
    "T002": {
        "name": "Rohan",
        "dept": "Python",
        "scores": {"week1": 55, "week2": 62, "week3": 70},
    },
    "T003": {
        "name": "Sneha",
        "dept": ".NET",
        "scores": {"week1": 90, "week2": 87, "week3": 95},
    },
    "T004": {
        "name": "Aditya",
        "dept": ".NET",
        "scores": {"week1": 45, "week2": 50, "week3": 58},
    },
}


def get_average(trainee_id: str) -> float:
    """Return the mean score across all weeks for ``trainee_id``.

    Raises:
        ValueError: If ``trainee_id`` is not in TRAINEES.
    """
    trainee = TRAINEES.get(trainee_id)
    if trainee is None:
        raise ValueError(f"unknown trainee id: {trainee_id}")

    scores = trainee["scores"]
    return sum(scores.values()) / len(scores)


def top_week(trainee_id: str) -> tuple[str, int]:
    """Return the ``(week_name, score)`` pair with the highest score.

    Raises:
        ValueError: If ``trainee_id`` is not in TRAINEES.
    """
    trainee = TRAINEES.get(trainee_id)
    if trainee is None:
        raise ValueError(f"unknown trainee id: {trainee_id}")

    return max(trainee["scores"].items(), key=lambda item: item[1])


def add_week(trainee_id: str, week: str, score: int) -> None:
    """Add or overwrite ``week`` for an existing trainee.

    Raises:
        ValueError: If ``trainee_id`` is not in TRAINEES.
    """
    trainee = TRAINEES.get(trainee_id)
    if trainee is None:
        raise ValueError(f"unknown trainee id: {trainee_id}")

    trainee["scores"][week] = score


def safe_nested_get(data: dict, *keys: str, default: object = None) -> object:
    """Walk ``keys`` through nested dicts, returning ``default`` on any miss."""
    current: object = data
    for key in keys:
        if not isinstance(current, dict) or key not in current:
            return default
        current = current[key]
    return current


def averages_dict() -> dict[str, float]:
    """Map every trainee id to their average score, rounded to one decimal."""
    return {trainee_id: round(get_average(trainee_id), 1) for trainee_id in TRAINEES}


def dept_filter(dept: str) -> dict[str, str]:
    """Map trainee id -> name for everyone in ``dept``."""
    return {
        trainee_id: trainee["name"]
        for trainee_id, trainee in TRAINEES.items()
        if trainee["dept"] == dept
    }


def score_lookup() -> dict[str, dict[str, int]]:
    """Invert the structure into trainee name -> their scores dict."""
    return {trainee["name"]: trainee["scores"] for _, trainee in TRAINEES.items()}


def top_performers(threshold: float = 75.0) -> dict[str, float]:
    """Map trainee id -> average for averages strictly above ``threshold``."""
    averages = averages_dict()
    return {
        trainee_id: average
        for trainee_id, average in averages.items()
        if average > threshold
    }


def main() -> None:
    for trainee_id in TRAINEES:
        print(f"get_average('{trainee_id}') -> {get_average(trainee_id)}")

    print(f"top_week('T003') -> {top_week('T003')}")

    # Task 2 demos run before add_week mutates T001, so the averages match
    # the original dataset.
    print()
    print(f"averages_dict() -> {averages_dict()}")
    print(f"dept_filter('.NET') -> {dept_filter('.NET')}")
    print(f"score_lookup() -> {score_lookup()}")
    print(f"top_performers(75.0) -> {top_performers(75.0)}")

    print()
    add_week("T001", "week4", 95)
    print(f"after add_week('T001', 'week4', 95): {TRAINEES['T001']['scores']}")

    print(
        "safe_nested_get(TRAINEES, 'T001', 'scores', 'week1') -> "
        f"{safe_nested_get(TRAINEES, 'T001', 'scores', 'week1')}"
    )
    print(
        "safe_nested_get(..., 'week99', default=0) -> "
        f"{safe_nested_get(TRAINEES, 'T001', 'scores', 'week99', default=0)}"
    )

    try:
        get_average("T999")
    except ValueError as exc:
        print(f"get_average('T999') -> ValueError: {exc}")


if __name__ == "__main__":
    main()
