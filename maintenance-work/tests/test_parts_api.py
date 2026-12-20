from unittest.mock import MagicMock, patch

from api.app import create_app


def _post_part(client, session, data):
    """Helper to POST a part issue with a mocked session."""
    with patch("api.routes.SessionLocal") as mock_session:
        mock_session.return_value.__enter__.return_value = session
        return client.post("/api/v1/work-orders/WO001/parts", json=data)


def test_negative_unit_cost_returns_422():
    app = create_app()
    client = app.test_client()

    session = MagicMock()

    response = _post_part(client, session, {
        "part_no": "MOTOR-BEARING",
        "qty": 2,
        "unit_cost": -10.0,
    })

    assert response.status_code == 422


def test_non_numeric_unit_cost_returns_422():
    app = create_app()
    client = app.test_client()

    session = MagicMock()

    response = _post_part(client, session, {
        "part_no": "MOTOR-BEARING",
        "qty": 2,
        "unit_cost": "not-a-number",
    })

    assert response.status_code == 422


def test_nan_unit_cost_returns_422():
    app = create_app()
    client = app.test_client()

    session = MagicMock()

    response = _post_part(client, session, {
        "part_no": "MOTOR-BEARING",
        "qty": 2,
        "unit_cost": "nan",
    })

    assert response.status_code == 422


def test_infinity_unit_cost_returns_422():
    app = create_app()
    client = app.test_client()

    session = MagicMock()

    response = _post_part(client, session, {
        "part_no": "MOTOR-BEARING",
        "qty": 2,
        "unit_cost": "inf",
    })

    assert response.status_code == 422


def test_valid_unit_cost_returns_201():
    app = create_app()
    client = app.test_client()

    session = MagicMock()
    session.get.return_value = None  # work order will be set below

    # Mock the work order lookup
    wo = MagicMock()
    wo.status = "in_progress"
    session.get.return_value = wo

    # Mock stock lookup
    stock = MagicMock()
    stock.quantity = 10
    session.execute.return_value.scalar_one_or_none.return_value = stock

    response = _post_part(client, session, {
        "part_no": "MOTOR-BEARING",
        "qty": 2,
        "unit_cost": "10.50",
    })

    assert response.status_code == 201
