from datetime import datetime

from intake.priority import calculate_priority, calculate_due_by


def test_priority_matrix():
    assert calculate_priority("major", "none", "B") == "P1"
    assert calculate_priority("none", "line_down", "B") == "P1"
    assert calculate_priority("minor", "none", "B") == "P2"
    assert calculate_priority("none", "partial", "B") == "P2"
    assert calculate_priority("none", "none", "A") == "P2"
    assert calculate_priority("none", "none", "B") == "P3"
    assert calculate_priority("none", "other", "B") == "P4"


def test_p1_due_time():
    created_at = datetime(2026, 12, 13, 10, 0)
    due_by = calculate_due_by("P1", created_at)

    assert (due_by - created_at).total_seconds() == 1800