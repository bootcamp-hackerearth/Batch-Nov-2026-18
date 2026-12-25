from unittest.mock import MagicMock, patch

from api.app import create_app
from api.models import Asset, WorkOrder


def test_close_without_repair_record_returns_422():
    app = create_app()
    client = app.test_client()

    work_order = MagicMock(spec=WorkOrder)
    work_order.status = "completed"
    work_order.action_taken = None
    work_order.technician_id = "TECH001"

    session = MagicMock()
    session.get.return_value = work_order

    with patch("api.routes.SessionLocal") as mock_session:
        mock_session.return_value.__enter__.return_value = session

        response = client.post(
            "/api/v1/work-orders/WO001/close",
            json={
                "cause_code": "MECH001",
                "downtime_min": 60
            }
        )

    assert response.status_code == 422


def _make_close_mocks(priority="P1"):
    work_order = MagicMock(spec=WorkOrder)
    work_order.status = "completed"
    work_order.action_taken = "repaired"
    work_order.technician_id = "TECH001"
    work_order.asset_id = "ASSET001"
    work_order.request_id = "REQ001"

    asset = MagicMock(spec=Asset)
    asset.cause_codes = ["MECH001"]

    breakdown = MagicMock()
    breakdown.priority = priority

    session = MagicMock()
    session.get.side_effect = [work_order, asset, breakdown]
    return session


def test_close_root_cause_whitespace_p1_returns_422():
    app = create_app()
    client = app.test_client()

    session = _make_close_mocks("P1")

    with patch("api.routes.SessionLocal") as mock_session:
        mock_session.return_value.__enter__.return_value = session

        response = client.post(
            "/api/v1/work-orders/WO001/close",
            json={
                "cause_code": "MECH001",
                "downtime_min": 60,
                "root_cause_text": "   "
            }
        )

    assert response.status_code == 422


def test_close_root_cause_integer_returns_422():
    app = create_app()
    client = app.test_client()

    session = _make_close_mocks("P1")

    with patch("api.routes.SessionLocal") as mock_session:
        mock_session.return_value.__enter__.return_value = session

        response = client.post(
            "/api/v1/work-orders/WO001/close",
            json={
                "cause_code": "MECH001",
                "downtime_min": 60,
                "root_cause_text": 42
            }
        )

    assert response.status_code == 422


def test_close_root_cause_valid_returns_200():
    app = create_app()
    client = app.test_client()

    session = _make_close_mocks("P1")

    with patch("api.routes.SessionLocal") as mock_session:
        mock_session.return_value.__enter__.return_value = session

        response = client.post(
            "/api/v1/work-orders/WO001/close",
            json={
                "cause_code": "MECH001",
                "downtime_min": 60,
                "root_cause_text": "  root cause text  "
            }
        )

    assert response.status_code == 200
    # verify normalized value stored on repair record via session.add call
    added = session.add.call_args[0][0]
    assert added.root_cause_text == "root cause text"
