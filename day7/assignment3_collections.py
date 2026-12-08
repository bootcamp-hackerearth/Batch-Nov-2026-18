"""Day 7 Assignment 3: collections.defaultdict and collections.Counter."""

from collections import Counter, defaultdict

EVENTS: list[tuple[str, str, str]] = [
    ('Alice', 'Python', 'pass'),
    ('Bob', 'Git', 'fail'),
    ('Charlie', 'Python', 'pass'),
    ('Alice', 'Git', 'pass'),
    ('Bob', 'Python', 'fail'),
    ('Diana', 'Python', 'pass'),
    ('Charlie', 'Git', 'pass'),
    ('Diana', 'Git', 'fail'),
    ('Eve', 'Python', 'fail'),
    ('Eve', 'Git', 'fail'),
]


# Verbose equivalent WITHOUT defaultdict (adds 2 extra initialization lines + branching):
# def trainee_modules_verbose(events: list[tuple[str, str, str]]) -> dict[str, list[str]]:
#     groups: dict[str, list[str]] = {}
#     for name, module, _ in events:
#         if name not in groups:       # <-- extra check eliminated by defaultdict
#             groups[name] = []        # <-- extra init eliminated by defaultdict
#         groups[name].append(module)
#     return groups
def trainee_modules(events: list[tuple[str, str, str]]) -> dict[str, list[str]]:
    """Group attempted module names per trainee using defaultdict(list)."""
    groups: defaultdict[str, list[str]] = defaultdict(list)
    for name, module, _ in events:
        groups[name].append(module)
    return dict(groups)


def pass_by_module(events: list[tuple[str, str, str]]) -> dict[str, set[str]]:
    """Collect unique passing trainees per module using defaultdict(set)."""
    passed: defaultdict[str, set[str]] = defaultdict(set)
    for name, module, outcome in events:
        if outcome == 'pass':
            passed[module].add(name)
    return dict(passed)


def outcome_counts(events: list[tuple[str, str, str]]) -> dict[str, Counter[str]]:
    """Count pass/fail outcomes per module using defaultdict(Counter)."""
    counts: defaultdict[str, Counter[str]] = defaultdict(Counter)
    for _, module, outcome in events:
        counts[module][outcome] += 1
    return dict(counts)


def top_modules(events: list[tuple[str, str, str]], n: int = 3) -> list[tuple[str, int]]:
    """Return top n modules by attempt count via Counter.most_common()."""
    totals = Counter(module for _, module, _ in events)
    return totals.most_common(n)


def compare_documents(doc_a: list[str], doc_b: list[str]) -> tuple[Counter[str], Counter[str]]:
    """Stretch: compare word counts between two documents using Counter - and &."""
    ca = Counter(doc_a)
    cb = Counter(doc_b)
    return ca - cb, ca & cb


def main() -> None:
    """Run all Day 7 Assignment 3 demonstrations."""
    print('trainee_modules ->', trainee_modules(EVENTS))
    print('pass_by_module  ->', pass_by_module(EVENTS))
    print('outcome_counts  ->', outcome_counts(EVENTS))
    print('top_modules     ->', top_modules(EVENTS, n=3))

    only_a, both = compare_documents(
        ['python', 'flask', 'api', 'python'],
        ['flask', 'sql', 'docker'],
    )
    print('Counter stretch -> A-B:', only_a, '| A&B:', both)


if __name__ == '__main__':
    main()

# Reflection:
# `defaultdict(list)` removes the `if key not in d: d[key] = []` boilerplate on every grouping
# site (saving 2 lines per grouping loop and avoiding easy-to-forget KeyError initialization bugs).
