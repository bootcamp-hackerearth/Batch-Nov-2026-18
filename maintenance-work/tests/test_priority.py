
from intake.priority import calculate_priority


def test_T01_priority_matrix():
    result = calculate_priority(
        safety_impact="major",
        production_impact="none",
        criticality="B"
    )

    assert result == "P1"

def test_priority_P1_when_production_line_down():
    result = calculate_priority("none", "line_down", "B")
    assert result == "P1"


def test_priority_P2_when_safety_minor():
    result = calculate_priority("minor", "none", "B")
    assert result == "P2"


def test_priority_P2_when_production_partial():
    result = calculate_priority("none", "partial", "B")
    assert result == "P2"


def test_priority_P2_when_asset_criticality_A():
    result = calculate_priority("none", "none", "A")
    assert result == "P2"


def test_priority_P3_when_asset_criticality_B():
    result = calculate_priority("none", "none", "B")
    assert result == "P3"


def test_priority_P3_when_asset_criticality_C():
    result = calculate_priority("none", "none", "C")
    assert result == "P3"
