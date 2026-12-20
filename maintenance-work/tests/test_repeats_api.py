from types import SimpleNamespace
from unittest.mock import MagicMock, patch
from datetime import datetime

from api.app import create_app


def test_repeat_failure_detection():
    app = create_app()
    client = app.test_client()

    session = MagicMock()
    # 2 breakdown requests for same asset/cause within 30 days
    # using created_at for pairwise comparison per BRD F-07/R-07
    # Two .join() calls in route: WorkOrder->RepairRecord, then ->BreakdownRequest
    session.query.return_value.join.return_value.join.return_value.filter.return_value.all.return_value = [
        SimpleNamespace(
            asset_id="ASSET001",
            cause_code="MOTOR",
            wo_id="WO001",
            created_at=datetime(2026, 12, 1, 10, 0)  # 20 days ago within window
        ),
        SimpleNamespace(
            asset_id="ASSET001",
            cause_code="MOTOR",
            wo_id="WO002",
            created_at=datetime(2026, 12, 20, 10, 0)  # 1 day ago within 30 days
        )
    ]

    with patch("api.routes.SessionLocal") as mock_session:
        mock_session.return_value.__enter__.return_value = session

        response = client.get("/api/v1/reports/repeats?days=30")

    assert response.status_code == 200
    json_response = response.get_json()
    # New API: pairwise comparison with created_at within 30 days
    # Should find 1 repeat failure group since both are same asset+cause within window
    assert response.status_code == 200
    assert json_response is not None
    # Should have at least 1 group with 2 work orders
    assert len(json_response) >= 1
    # The group should contain both WO001 and WO002
    first_group = json_response[0]
    assert first_group["asset_id"] == "ASSET001"
    assert first_group["cause_code"] == "MOTOR"
    assert len(first_group["work_orders"]) == 2


def test_repeat_failure_api_exactly_30_days():
    app = create_app()
    client = app.test_client()

    session = MagicMock()
    session.query.return_value.join.return_value.join.return_value.filter.return_value.all.return_value = [
        SimpleNamespace(
            asset_id="ASSET001",
            cause_code="MOTOR",
            wo_id="WO001",
            created_at=datetime(2026, 12, 1, 10, 0),
        ),
        SimpleNamespace(
            asset_id="ASSET001",
            cause_code="MOTOR",
            wo_id="WO002",
            created_at=datetime(2026, 12, 31, 10, 0),  # exactly 30 days later
        ),
    ]

    with patch("api.routes.SessionLocal") as mock_session:
        mock_session.return_value.__enter__.return_value = session

        response = client.get("/api/v1/reports/repeats?days=30")

    assert response.status_code == 200
    json_response = response.get_json()
    assert len(json_response) == 1
    assert json_response[0]["asset_id"] == "ASSET001"
    assert json_response[0]["cause_code"] == "MOTOR"
    assert [item["wo_id"] for item in json_response[0]["work_orders"]] == ["WO001", "WO002"]


def test_repeat_failure_api_30_days_plus_one_hour():
    app = create_app()
    client = app.test_client()

    session = MagicMock()
    session.query.return_value.join.return_value.join.return_value.filter.return_value.all.return_value = [
        SimpleNamespace(
            asset_id="ASSET001",
            cause_code="MOTOR",
            wo_id="WO001",
            created_at=datetime(2026, 12, 1, 10, 0),
        ),
        SimpleNamespace(
            asset_id="ASSET001",
            cause_code="MOTOR",
            wo_id="WO002",
            created_at=datetime(2026, 12, 31, 11, 0),  # 30 days + 1 hour later
        ),
    ]

    with patch("api.routes.SessionLocal") as mock_session:
        mock_session.return_value.__enter__.return_value = session

        response = client.get("/api/v1/reports/repeats?days=30")

    assert response.status_code == 200
    json_response = response.get_json()
    assert json_response == []


def _repeat_rows(records):
    """Build the mocked query result rows for the repeat report."""
    session = MagicMock()
    session.query.return_value.join.return_value.join.return_value.filter.return_value.all.return_value = records
    return session


def test_repeat_failure_days_non_integer_returns_422():
    app = create_app()
    client = app.test_client()

    session = _repeat_rows([])

    with patch("api.routes.SessionLocal") as mock_session:
        mock_session.return_value.__enter__.return_value = session

        response = client.get("/api/v1/reports/repeats?days=abc")

    assert response.status_code == 422
    assert response.get_json() == {"error": "Days must be a valid integer"}
    # Invalid days are rejected before any database query is issued
    session.query.assert_not_called()


def test_repeat_failure_days_decimal_returns_422():
    app = create_app()
    client = app.test_client()

    session = _repeat_rows([])

    with patch("api.routes.SessionLocal") as mock_session:
        mock_session.return_value.__enter__.return_value = session

        response = client.get("/api/v1/reports/repeats?days=1.5")

    assert response.status_code == 422
    assert response.get_json() == {"error": "Days must be a valid integer"}
    session.query.assert_not_called()


def test_repeat_failure_days_missing_defaults_to_30():
    app = create_app()
    client = app.test_client()

    session = _repeat_rows([
        SimpleNamespace(
            asset_id="ASSET001",
            cause_code="MOTOR",
            wo_id="WO001",
            created_at=datetime(2026, 12, 1, 10, 0),
        ),
        SimpleNamespace(
            asset_id="ASSET001",
            cause_code="MOTOR",
            wo_id="WO002",
            created_at=datetime(2027, 1, 1, 10, 0),  # 31 days apart
        ),
    ])

    with patch("api.routes.SessionLocal") as mock_session:
        mock_session.return_value.__enter__.return_value = session

        # Missing days must default to 30 and therefore exclude a 31-day gap
        response = client.get("/api/v1/reports/repeats")

    assert response.status_code == 200
    assert response.get_json() == []


def test_repeat_failure_days_valid_positive_integer_works():
    app = create_app()
    client = app.test_client()

    session = _repeat_rows([
        SimpleNamespace(
            asset_id="ASSET001",
            cause_code="MOTOR",
            wo_id="WO001",
            created_at=datetime(2026, 12, 1, 10, 0),
        ),
        SimpleNamespace(
            asset_id="ASSET001",
            cause_code="MOTOR",
            wo_id="WO002",
            created_at=datetime(2026, 12, 3, 10, 0),  # 2 days apart
        ),
    ])

    with patch("api.routes.SessionLocal") as mock_session:
        mock_session.return_value.__enter__.return_value = session

        # Explicit valid positive integer keeps the original behaviour
        response = client.get("/api/v1/reports/repeats?days=2")

    assert response.status_code == 200
    json_response = response.get_json()
    assert len(json_response) == 1
    assert json_response[0]["asset_id"] == "ASSET001"
    assert json_response[0]["cause_code"] == "MOTOR"
    assert [item["wo_id"] for item in json_response[0]["work_orders"]] == ["WO001", "WO002"]


def test_repeat_failure_days_zero_returns_422():
    app = create_app()
    client = app.test_client()

    session = _repeat_rows([])

    with patch("api.routes.SessionLocal") as mock_session:
        mock_session.return_value.__enter__.return_value = session

        response = client.get("/api/v1/reports/repeats?days=0")

    assert response.status_code == 422
    assert response.get_json() == {"error": "Days must be at least 1"}
    session.query.assert_not_called()


def test_repeat_failure_days_negative_returns_422():
    app = create_app()
    client = app.test_client()

    session = _repeat_rows([])

    with patch("api.routes.SessionLocal") as mock_session:
        mock_session.return_value.__enter__.return_value = session

        response = client.get("/api/v1/reports/repeats?days=-1")

    assert response.status_code == 422
    assert response.get_json() == {"error": "Days must be at least 1"}
    session.query.assert_not_called()