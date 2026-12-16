from unittest.mock import MagicMock, patch

from api.app import create_app
from api.models import WorkOrder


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