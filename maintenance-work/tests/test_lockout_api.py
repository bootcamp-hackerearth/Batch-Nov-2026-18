from datetime import datetime
from unittest.mock import MagicMock, patch

from api.app import create_app
from api.models import Asset, WorkOrder


def test_start_without_lockout_returns_422():
    app = create_app()
    client = app.test_client()

    work_order = MagicMock(spec=WorkOrder)
    work_order.status = "assigned"
    work_order.asset_id = "ASSET001"

    asset = MagicMock(spec=Asset)
    asset.energy_types = ["mechanical"]

    session = MagicMock()
    session.get.side_effect = [work_order, asset]

    with patch("api.routes.SessionLocal") as mock_session:
        mock_session.return_value.__enter__.return_value = session

        response = client.post(
            "/api/v1/work-orders/WO001/start",
            json={"lock_out_confirmed": False}
        )

    assert response.status_code == 422


def test_start_lock_number_whitespace_returns_422():
    app = create_app()
    client = app.test_client()

    work_order = MagicMock(spec=WorkOrder)
    work_order.status = "assigned"
    work_order.asset_id = "ASSET001"

    asset = MagicMock(spec=Asset)
    asset.energy_types = ["mechanical"]

    session = MagicMock()
    session.get.side_effect = [work_order, asset]

    with patch("api.routes.SessionLocal") as mock_session:
        mock_session.return_value.__enter__.return_value = session

        response = client.post(
            "/api/v1/work-orders/WO001/start",
            json={"lock_out_confirmed": True, "lock_number": "   "}
        )

    assert response.status_code == 422


def test_start_lock_number_integer_returns_422():
    app = create_app()
    client = app.test_client()

    work_order = MagicMock(spec=WorkOrder)
    work_order.status = "assigned"
    work_order.asset_id = "ASSET001"

    asset = MagicMock(spec=Asset)
    asset.energy_types = ["mechanical"]

    session = MagicMock()
    session.get.side_effect = [work_order, asset]

    with patch("api.routes.SessionLocal") as mock_session:
        mock_session.return_value.__enter__.return_value = session

        response = client.post(
            "/api/v1/work-orders/WO001/start",
            json={"lock_out_confirmed": True, "lock_number": 42}
        )

    assert response.status_code == 422


def test_start_lock_number_null_returns_422():
    app = create_app()
    client = app.test_client()

    work_order = MagicMock(spec=WorkOrder)
    work_order.status = "assigned"
    work_order.asset_id = "ASSET001"

    asset = MagicMock(spec=Asset)
    asset.energy_types = ["mechanical"]

    session = MagicMock()
    session.get.side_effect = [work_order, asset]

    with patch("api.routes.SessionLocal") as mock_session:
        mock_session.return_value.__enter__.return_value = session

        response = client.post(
            "/api/v1/work-orders/WO001/start",
            json={"lock_out_confirmed": True, "lock_number": None}
        )

    assert response.status_code == 422


def test_start_lock_number_valid_returns_200():
    app = create_app()
    client = app.test_client()

    work_order = MagicMock(spec=WorkOrder)
    work_order.status = "assigned"
    work_order.asset_id = "ASSET001"

    asset = MagicMock(spec=Asset)
    asset.energy_types = ["mechanical"]

    session = MagicMock()
    session.get.side_effect = [work_order, asset]

    with patch("api.routes.SessionLocal") as mock_session:
        mock_session.return_value.__enter__.return_value = session

        response = client.post(
            "/api/v1/work-orders/WO001/start",
            json={"lock_out_confirmed": True, "lock_number": "  L-1  "}
        )

    assert response.status_code == 200
    assert work_order.lock_number == "L-1"
    assert work_order.lock_out_confirmed is True
