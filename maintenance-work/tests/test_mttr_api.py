from datetime import datetime
from types import SimpleNamespace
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


def _make_wo(closed_at):
    wo = MagicMock()
    wo.wo_id = "WO1"
    wo.asset_id = "A1"
    wo.closed_at = closed_at
    return wo


def test_mttr_to_date_includes_same_day_closure():
    app = create_app()
    client = app.test_client()

    session = MagicMock()
    # self-returning chain so multiple .filter() calls work
    summary_chain = MagicMock()
    summary_chain.join.return_value = summary_chain
    summary_chain.filter.return_value = summary_chain
    summary_chain.one.return_value = (60, 1)

    details_chain = MagicMock()
    details_chain.join.return_value = details_chain
    details_chain.filter.return_value = details_chain
    details_chain.all.return_value = [
        SimpleNamespace(
            wo_id="WO1", asset_id="A1", asset_class="Motor",
            cause_code="C1", downtime_min=60,
            closed_at=datetime(2026, 12, 3, 14, 0)
        )
    ]

    def query_side_effect(*args, **kwargs):
        if not hasattr(query_side_effect, "calls"):
            query_side_effect.calls = 0
        query_side_effect.calls += 1
        if query_side_effect.calls == 1:
            return summary_chain
        return details_chain

    session.query.side_effect = query_side_effect

    with patch("api.routes.SessionLocal") as mock_session:
        mock_session.return_value.__enter__.return_value = session

        response = client.get("/api/v1/reports/mttr?to=2026-12-03")

    assert response.status_code == 200
    data = response.get_json()
    assert data["count"] == 1
    assert len(data["wo_details"]) == 1


def test_mttr_to_date_excludes_next_day_closure():
    app = create_app()
    client = app.test_client()

    session = MagicMock()
    summary_chain = MagicMock()
    summary_chain.join.return_value = summary_chain
    summary_chain.filter.return_value = summary_chain
    summary_chain.one.return_value = (0, 0)

    details_chain = MagicMock()
    details_chain.join.return_value = details_chain
    details_chain.filter.return_value = details_chain
    details_chain.all.return_value = []

    def query_side_effect(*args, **kwargs):
        if not hasattr(query_side_effect, "calls"):
            query_side_effect.calls = 0
        query_side_effect.calls += 1
        if query_side_effect.calls == 1:
            return summary_chain
        return details_chain

    session.query.side_effect = query_side_effect

    with patch("api.routes.SessionLocal") as mock_session:
        mock_session.return_value.__enter__.return_value = session

        response = client.get("/api/v1/reports/mttr?to=2026-12-03")

    assert response.status_code == 200
    data = response.get_json()
    assert data["count"] == 0
    assert data["wo_details"] == []
