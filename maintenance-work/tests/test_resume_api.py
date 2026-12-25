from unittest.mock import MagicMock, patch

from api.app import create_app
from api.models import WorkOrder


def _wo(status):
    wo = MagicMock(spec=WorkOrder)
    wo.status = status
    return wo


def test_complete_from_in_progress_returns_200():
    app = create_app()
    client = app.test_client()

    wo = _wo("in_progress")
    session = MagicMock()
    session.get.return_value = wo

    with patch("api.routes.SessionLocal") as mock_session:
        mock_session.return_value.__enter__.return_value = session
        response = client.post(
            "/api/v1/work-orders/WO001/complete",
            json={"action_taken": "repaired"}
        )

    assert response.status_code == 200
    assert wo.status == "completed"


def test_complete_from_waiting_parts_returns_409():
    app = create_app()
    client = app.test_client()

    wo = _wo("waiting_parts")
    session = MagicMock()
    session.get.return_value = wo

    with patch("api.routes.SessionLocal") as mock_session:
        mock_session.return_value.__enter__.return_value = session
        response = client.post(
            "/api/v1/work-orders/WO001/complete",
            json={"action_taken": "repaired"}
        )

    assert response.status_code == 409


def test_resume_from_waiting_parts_returns_200():
    app = create_app()
    client = app.test_client()

    wo = _wo("waiting_parts")
    session = MagicMock()
    session.get.return_value = wo

    with patch("api.routes.SessionLocal") as mock_session:
        mock_session.return_value.__enter__.return_value = session
        response = client.post("/api/v1/work-orders/WO001/resume")

    assert response.status_code == 200
    assert wo.status == "in_progress"


def test_resume_from_non_waiting_returns_409():
    app = create_app()
    client = app.test_client()

    wo = _wo("in_progress")
    session = MagicMock()
    session.get.return_value = wo

    with patch("api.routes.SessionLocal") as mock_session:
        mock_session.return_value.__enter__.return_value = session
        response = client.post("/api/v1/work-orders/WO001/resume")

    assert response.status_code == 409


def test_complete_after_resume_returns_200():
    app = create_app()
    client = app.test_client()

    wo = _wo("waiting_parts")
    session = MagicMock()
    session.get.return_value = wo

    with patch("api.routes.SessionLocal") as mock_session:
        mock_session.return_value.__enter__.return_value = session
        # resume
        r1 = client.post("/api/v1/work-orders/WO001/resume")
        assert r1.status_code == 200
        # now complete
        r2 = client.post(
            "/api/v1/work-orders/WO001/complete",
            json={"action_taken": "repaired"}
        )
        assert r2.status_code == 200
        assert wo.status == "completed"
