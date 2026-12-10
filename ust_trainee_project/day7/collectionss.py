
from collections import Counter, defaultdict
from typing import Iterable

EVENTS: list[tuple[str, str, str]] = [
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


# Reflection verbose version without defaultdict:
# def trainee_modules_verbose(events):
#     groups = {}
#     for name, module, _ in events:
#         if name not in groups:
#             groups[name] = []
#         groups[name].append(module)
#     return groups
# defaultdict saves 2 lines of manual key-existence boilerplate per grouping loop.


def trainee_modules(events: Iterable[tuple[str, str, str]]) -> dict[str, list[str]]:
    """Return {trainee_name: [modules attempted in order]} using defaultdict(list)."""
    grouped: defaultdict[str, list[str]] = defaultdict(list)
    for name, module, _ in events:
        grouped[name].append(module)
    return dict(grouped)


def pass_by_module(events: Iterable[tuple[str, str, str]]) -> dict[str, set[str]]:
    """Return {module_name: {passing trainees}} using defaultdict(set)."""
    passed: defaultdict[str, set[str]] = defaultdict(set)
    for name, module, outcome in events:
        if outcome == "pass":
            passed[module].add(name)
    return dict(passed)


def outcome_counts(events: Iterable[tuple[str, str, str]]) -> dict[str, Counter[str]]:
    """Return {module_name: Counter(outcomes)} using defaultdict(Counter)."""
    tallies: defaultdict[str, Counter[str]] = defaultdict(Counter)
    for _, module, outcome in events:
        tallies[module][outcome] += 1
    return dict(tallies)


def top_modules(
    events: Iterable[tuple[str, str, str]], n: int = 3
) -> list[tuple[str, int]]:
    """Return top n modules by attempt count using Counter.most_common()."""
    counts = Counter(module for _, module, _ in events)
    return counts.most_common(n)


# Stretch: Counter arithmetic on word lists
def compare_document_words(doc_a_words: list[str], doc_b_words: list[str]) -> dict[str, Counter[str]]:
    """Return unique-to-A and shared word Counters using Counter arithmetic."""
    counter_a = Counter(doc_a_words)
    counter_b = Counter(doc_b_words)
    return {
        "only_in_a": counter_a - counter_b,
        "in_both": counter_a & counter_b,
    }


if __name__ == "__main__":
    print("trainee_modules:", trainee_modules(EVENTS))
    print("pass_by_module:", pass_by_module(EVENTS))
    print("outcome_counts:", outcome_counts(EVENTS))
    print("top_modules:", top_modules(EVENTS))