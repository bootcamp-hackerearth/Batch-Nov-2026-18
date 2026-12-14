from collections import Counter, defaultdict

EVENTS = [
    ("Alice", "Python", "pass"),
    ("Bob", "Git", "fail"),
    ("Charlie", "Python", "pass"),
    ("Alice", "Git", "pass"),
    ("Bob", "Python", "fail"),
    ("Diana", "Python", "pass"),
    ("Charlie", "Git", "pass"),
    ("Diana", "Git", "fail"),
    ("Eve", "Python", "fail"),
    ("Eve", "Git", "fail"),
]


def trainee_modules(events: list[tuple[str, str, str]]) -> dict[str, list[str]]:
    """Map each trainee to the modules they attempted, in event order."""
    grouped: defaultdict[str, list[str]] = defaultdict(list)
    for name, module, _ in events:
        grouped[name].append(module)
    return dict(grouped)


def pass_by_module(events: list[tuple[str, str, str]]) -> dict[str, set[str]]:
    """Map each module to the set of trainees who passed it."""
    passed: defaultdict[str, set[str]] = defaultdict(set)
    for name, module, outcome in events:
        if outcome == "pass":
            passed[module].add(name)
    return dict(passed)


def outcome_counts(
    events: list[tuple[str, str, str]],
) -> dict[str, Counter]:
    """Map each module to a Counter of its outcomes."""
    counts: defaultdict[str, Counter] = defaultdict(Counter)
    for _, module, outcome in events:
        counts[module][outcome] += 1
    return dict(counts)


def top_modules(
    events: list[tuple[str, str, str]], n: int = 3
) -> list[tuple[str, int]]:
    """Return the ``n`` modules with the most attempts, most common first."""
    module_counts = Counter(module for _, module, _ in events)
    return module_counts.most_common(n)


def main() -> None:
    print(f"trainee_modules(EVENTS) -> {trainee_modules(EVENTS)}")
    print(f"pass_by_module(EVENTS) -> {pass_by_module(EVENTS)}")
    print(f"outcome_counts(EVENTS) -> {outcome_counts(EVENTS)}")
    print(f"top_modules(EVENTS) -> {top_modules(EVENTS)}")


if __name__ == "__main__":
    main()
