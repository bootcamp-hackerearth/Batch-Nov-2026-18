
from intake.request import BreakdownRequest
import pytest


def create_request():
    return BreakdownRequest(
        "BR001", "ASSET001", "operator",
        "Motor overheating", "major", "line_down",
        "P1", "2026-12-06"
    )


def test_valid_breakdown_request():
    request = create_request()
    assert request.symptom == "Motor overheating"


def test_symptom_over_500_characters():
    with pytest.raises(ValueError):
        BreakdownRequest(
            "BR001", "ASSET001", "operator",
            "A" * 501, "major", "none",
            "P1", "2026-12-06"
        )


def test_invalid_safety_impact():
    with pytest.raises(ValueError):
        BreakdownRequest(
            "BR001", "ASSET001", "operator",
            "Motor issue", "bad_impact", "none",
            "P3", "2026-12-06"
        )


def test_invalid_production_impact():
    with pytest.raises(ValueError):
        BreakdownRequest(
            "BR001", "ASSET001", "operator",
            "Motor issue", "none", "bad_impact",
            "P3", "2026-12-06"
        )
