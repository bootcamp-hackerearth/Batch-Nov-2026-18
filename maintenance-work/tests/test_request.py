from datetime import datetime, timezone

import pytest

from intake.request import create_breakdown_request

CREATED = datetime(2026, 12, 4, 9, 0, tzinfo=timezone.utc)


def test_create_breakdown_request_calculates_priority():
    request = create_breakdown_request(
        asset_id="A-001",
        reported_by="Operator",
        symptom="Pump stopped",
        safety_impact="none",
        production_impact="none",
        criticality="A",
        request_id="REQ-001",
        created_at=CREATED,
    )

    assert request.asset_id == "A-001"
    assert request.reported_by == "Operator"
    assert request.symptom == "Pump stopped"
    assert request.safety_impact == "none"
    assert request.production_impact == "none"
    assert request.priority == "P2"
    assert request.request_id == "REQ-001"
    assert request.created_at == CREATED


def test_create_breakdown_request_sets_created_at_by_default():
    request = create_breakdown_request(
        "A-001",
        "Operator",
        "Pump stopped",
        "none",
        "none",
        "B",
        "REQ-001",
    )

    assert request.created_at is not None


def test_create_breakdown_request_rejects_invalid_safety_impact():
    with pytest.raises(ValueError):
        create_breakdown_request(
            "A-001",
            "Operator",
            "Pump stopped",
            "invalid",
            "none",
            "B",
            "REQ-001",
            CREATED,
        )


def test_create_breakdown_request_rejects_invalid_production_impact():
    with pytest.raises(ValueError):
        create_breakdown_request(
            "A-001",
            "Operator",
            "Pump stopped",
            "none",
            "invalid",
            "B",
            "REQ-001",
            CREATED,
        )


def test_create_breakdown_request_rejects_long_symptom():
    with pytest.raises(ValueError):
        create_breakdown_request(
            "A-001",
            "Operator",
            "x" * 501,
            "none",
            "none",
            "B",
            "REQ-001",
            CREATED,
        )
