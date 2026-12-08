"""Day 7 Assignment 3: collections.defaultdict & Counter."""

from collections import Counter, defaultdict

EVENTS: list[tuple[str, str, str]] = [
    ('Alice', 'Python', 'pass'), ('Bob', 'Git', 'fail'), ('Charlie', 'Python', 'pass'),
    ('Alice', 'Git', 'pass'), ('Bob', 'Python', 'fail'), ('Diana', 'Python', 'pass'),
    ('Charlie', 'Git', 'pass'), ('Diana', 'Git', 'fail'), ('Eve', 'Python', 'fail'),
    ('Eve', 'Git', 'fail'),
]


# Verbose non-defaultdict version (adds `if name not in groups: groups[name] = []`, 2 extra lines):
# def trainee_modules_verbose(events):
#     groups = {}
#     for name, mod, _ in events:
#         if name not in groups: groups[name] = []
#         groups[name].append(mod)
#     return groups
def trainee_modules(events: list[tuple[str, str, str]]) -> dict[str, list[str]]:
    """Group attempted modules per trainee with defaultdict(list)."""
    groups: defaultdict[str, list[str]] = defaultdict(list)
    for name, mod, _ in events:
        groups[name].append(mod)
    return dict(groups)


def pass_by_module(events: list[tuple[str, str, str]]) -> dict[str, set[str]]:
    """Map each module to the set of trainees who passed it."""
    passed: defaultdict[str, set[str]] = defaultdict(set)
    for name, mod, outcome in events:
        if outcome == 'pass':
            passed[mod].add(name)
    return dict(passed)


def outcome_counts(events: list[tuple[str, str, str]]) -> dict[str, Counter[str]]:
    """Count pass/fail outcomes per module with defaultdict(Counter)."""
    counts: defaultdict[str, Counter[str]] = defaultdict(Counter)
    for _, mod, outcome in events:
        counts[mod][outcome] += 1
    return dict(counts)


def top_modules(events: list[tuple[str, str, str]], n: int = 3) -> list[tuple[str, int]]:
    """Return top n modules by attempt count via Counter.most_common()."""
    return Counter(mod for _, mod, _ in events).most_common(n)


def compare_docs(doc_a: list[str], doc_b: list[str]) -> tuple[Counter[str], Counter[str]]:
    """Stretch: Counter subtraction (A - B) and intersection (A & B)."""
    ca, cb = Counter(doc_a), Counter(doc_b)
    return ca - cb, ca & cb


if __name__ == '__main__':
    print('trainee_modules:', trainee_modules(EVENTS))
    print('pass_by_module :', pass_by_module(EVENTS))
    print('outcome_counts :', outcome_counts(EVENTS))
    print('top_modules    :', top_modules(EVENTS, 3))
    print('Counter stretch:', compare_docs(['python', 'flask', 'api', 'python'], ['flask', 'sql']))

# Reflection: `defaultdict(list)` saves 2 boilerplate lines (`if key not in d: d[key] = []`) on
# every grouping loop and avoids forgetting to initialize missing keys.
