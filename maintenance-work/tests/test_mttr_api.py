from unittest.mock import MagicMock, patch

from api.app import create_app


def test_mttr_calculation():
    app = create_app()
    client = app.test_client()

    session = MagicMock()
    session.query.return_value.join.return_value.filter.return_value.one.return_value = (
        60,
        3
    )
    session.query.return_value.join.return_value.filter.return_value.all.return_value = []

    with patch("api.routes.SessionLocal") as mock_session:
        mock_session.return_value.__enter__.return_value = session

        response = client.get("/api/v1/reports/mttr")

    assert response.status_code == 200
    assert response.get_json() == {
        "mttr_min": 60,
        "count": 3,
        "wo_details": []
    }