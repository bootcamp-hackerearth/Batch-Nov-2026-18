from types import SimpleNamespace
from unittest.mock import MagicMock, patch
from datetime import datetime

from api.app import create_app


def test_get_work_orders_includes_new_fields():
    app = create_app()
    client = app.test_client()

    session = MagicMock()

    wo = SimpleNamespace(
        wo_id="WO001",
        request_id="REQ001",
        asset_id="ASSET001",
        status="in_progress",
        started_at=datetime(2026, 12, 3, 11, 30),
        due_by=datetime(2026, 12, 3, 11, 0),
        technician_id="TECH001",
    )

    br = SimpleNamespace(
        request_id="REQ001",
        priority="P2",
        created_at=datetime(2026, 12, 3, 10, 0),
    )

    asset = SimpleNamespace(
        asset_id="ASSET001",
        asset_class="Motor",
    )

    session.execute.return_value.all.return_value = [(wo, br, asset)]

    with patch("api.routes.SessionLocal") as mock_session:
        mock_session.return_value.__enter__.return_value = session

        response = client.get("/api/v1/work-orders")

    assert response.status_code == 200
    data = response.get_json()
    assert len(data) == 1

    item = data[0]
    assert item["wo_id"] == "WO001"
    assert item["created_at"] == "2026-12-03T10:00:00"
    assert item["asset_class"] == "Motor"
    # (11:30 - 10:00) = 90 minutes
    assert item["response_time_minutes"] == 90.0


def test_get_work_orders_response_time_null_when_not_started():
    app = create_app()
    client = app.test_client()

    session = MagicMock()

    wo = SimpleNamespace(
        wo_id="WO001",
        request_id="REQ001",
        asset_id="ASSET001",
        status="new",
        started_at=None,
        due_by=datetime(2026, 12, 3, 11, 0),
        technician_id=None,
    )

    br = SimpleNamespace(
        request_id="REQ001",
        priority="P3",
        created_at=datetime(2026, 12, 3, 10, 0),
    )

    asset = SimpleNamespace(
        asset_id="ASSET001",
        asset_class="Pump",
    )

    session.execute.return_value.all.return_value = [(wo, br, asset)]

    with patch("api.routes.SessionLocal") as mock_session:
        mock_session.return_value.__enter__.return_value = session

        response = client.get("/api/v1/work-orders")

    assert response.status_code == 200
    data = response.get_json()
    assert len(data) == 1

    item = data[0]
    assert item["wo_id"] == "WO001"
    assert item["created_at"] == "2026-12-03T10:00:00"
    assert item["asset_class"] == "Pump"
    assert item["response_time_minutes"] is None
