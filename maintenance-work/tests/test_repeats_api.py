from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from api.app import create_app


def test_repeat_failure_detection():
    app = create_app()
    client = app.test_client()

    session = MagicMock()
    session.query.return_value.join.return_value.filter.return_value.all.return_value = [
        SimpleNamespace(
            asset_id="ASSET001",
            cause_code="MOTOR",
            wo_id="WO001"
        ),
        SimpleNamespace(
            asset_id="ASSET001",
            cause_code="MOTOR",
            wo_id="WO002"
        )
    ]

    with patch("api.routes.SessionLocal") as mock_session:
        mock_session.return_value.__enter__.return_value = session

        response = client.get("/api/v1/reports/repeats?days=30")

    assert response.status_code == 200
    assert response.get_json() == [{
        "asset_id": "ASSET001",
        "cause_code": "MOTOR",
        "wo_ids": ["WO001", "WO002"]
    }]