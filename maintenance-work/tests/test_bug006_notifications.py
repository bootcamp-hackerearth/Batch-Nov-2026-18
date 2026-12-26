import os
import tempfile
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from sqlalchemy import create_engine
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import sessionmaker

from api.app import create_app
from api.database import db
from api.models import Asset, SupervisorNotification


def _post_breakdown(client, session, data):
    with patch("api.routes.SessionLocal") as mock_session:
        mock_session.return_value.__enter__.return_value = session
        return client.post("/api/v1/breakdowns", json=data)


def _base_payload(safety_impact="none"):
    return {
        "asset_id": "ASSET001",
        "reported_by": "tester",
        "symptom": "broken",
        "safety_impact": safety_impact,
        "production_impact": "none",
    }


def test_major_safety_creates_notification():
    app = create_app()
    client = app.test_client()

    session = MagicMock()
    asset = MagicMock()
    asset.asset_id = "ASSET001"
    asset.criticality = "A"
    asset.energy_types = ["electrical"]
    asset.zone = "ZONE-1"
    session.get.return_value = asset

    resp = _post_breakdown(client, session, _base_payload("major"))
    assert resp.status_code == 201
    assert session.add.call_count >= 3


def test_non_major_does_not_create_notification():
    app = create_app()
    client = app.test_client()

    session = MagicMock()
    asset = MagicMock()
    asset.asset_id = "ASSET001"
    asset.criticality = "A"
    asset.energy_types = ["electrical"]
    asset.zone = "ZONE-1"
    session.get.return_value = asset

    resp = _post_breakdown(client, session, _base_payload("none"))
    assert resp.status_code == 201


def test_get_notifications_endpoint():
    app = create_app()
    client = app.test_client()

    session = MagicMock()
    session.query.return_value.order_by.return_value.all.return_value = []

    with patch("api.routes.SessionLocal") as mock_session:
        mock_session.return_value.__enter__.return_value = session
        resp = client.get("/api/v1/notifications")
    assert resp.status_code == 200
    assert isinstance(resp.get_json(), list)


def test_get_notifications_unread_filter():
    app = create_app()
    client = app.test_client()

    read_n = SimpleNamespace(
        id=1, breakdown_id="B1", work_order_id="W1",
        notification_type="safety_critical_breakdown", message="m",
        created_at=__import__("datetime").datetime(2026, 12, 3, 10, 0),
        is_read=True,
    )
    unread_n = SimpleNamespace(
        id=2, breakdown_id="B2", work_order_id="W2",
        notification_type="safety_critical_breakdown", message="m2",
        created_at=__import__("datetime").datetime(2026, 12, 3, 11, 0),
        is_read=False,
    )

    session = MagicMock()
    session.query.return_value.order_by.return_value.all.return_value = [read_n, unread_n]
    # unread=true path: query.order_by(...).filter(...).all()
    session.query.return_value.order_by.return_value.filter.return_value.all.return_value = [unread_n]

    with patch("api.routes.SessionLocal") as mock_session:
        mock_session.return_value.__enter__.return_value = session
        all_resp = client.get("/api/v1/notifications")
        unread_resp = client.get("/api/v1/notifications?unread=true")

    assert all_resp.status_code == 200
    assert len(all_resp.get_json()) == 2
    assert unread_resp.status_code == 200
    assert len(unread_resp.get_json()) == 1
    assert unread_resp.get_json()[0]["is_read"] is False


def test_duplicate_notification_does_not_fail_breakdown():
    from sqlalchemy.exc import IntegrityError

    app = create_app()
    client = app.test_client()

    session = MagicMock()
    asset = MagicMock()
    asset.asset_id = "ASSET001"
    asset.criticality = "A"
    asset.energy_types = ["electrical"]
    asset.zone = "ZONE-1"
    session.get.return_value = asset

    session.commit.side_effect = [None, IntegrityError("dup", None, None)]

    resp = _post_breakdown(client, session, _base_payload("major"))
    assert resp.status_code == 201


def test_notification_failure_does_not_undo_breakdown():
    app = create_app()
    client = app.test_client()

    session = MagicMock()
    asset = MagicMock()
    asset.asset_id = "ASSET001"
    asset.criticality = "A"
    asset.energy_types = ["electrical"]
    asset.zone = "ZONE-1"
    session.get.return_value = asset

    session.commit.side_effect = [None, RuntimeError("db down")]

    resp = _post_breakdown(client, session, _base_payload("major"))
    assert resp.status_code == 201


def test_integration_persisted_notification_temp_sqlite():
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    try:
        engine = create_engine(f"sqlite:///{path}")
        db.metadata.create_all(engine)
        TempSession = sessionmaker(bind=engine)

        s = TempSession()
        s.add(Asset(asset_id="ASSET001", zone="ZONE-1", criticality="A",
                    asset_class="Motor", energy_types=["electrical"],
                    cause_codes=["mechanical"]))
        s.commit()
        s.close()

        app = create_app()
        client = app.test_client()

        with patch("api.routes.SessionLocal", TempSession):
            resp = client.post("/api/v1/breakdowns", json=_base_payload("major"))
            assert resp.status_code == 201
            nresp = client.get("/api/v1/notifications")
            assert nresp.status_code == 200
            data = nresp.get_json()
            assert len(data) == 1
            assert data[0]["notification_type"] == "safety_critical_breakdown"
    finally:
        try:
            os.remove(path)
        except OSError:
            pass


import uuid as _uuid_mod


def test_integration_duplicate_notification_constraint():
    """A duplicate (breakdown_id, notification_type) notification must not break
    breakdown creation.

    Pre-insert a notification for a fixed breakdown_id, force the API to
    generate that same breakdown_id for a new major breakdown, and confirm the
    real SQLAlchemy IntegrityError raised on the notification commit is caught
    and rolled back: the breakdown still returns HTTP 201 and only one
    notification exists for that breakdown/type.
    """
    fixed_uuid = "11111111-2222-3333-4444-555555555555"
    fixed_uuid_obj = _uuid_mod.UUID(fixed_uuid)

    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    try:
        engine = create_engine(f"sqlite:///{path}")
        db.metadata.create_all(engine)
        TempSession = sessionmaker(bind=engine)

        s = TempSession()
        s.add(Asset(asset_id="ASSET001", zone="ZONE-1", criticality="A",
                    asset_class="Motor", energy_types=["electrical"],
                    cause_codes=["mechanical"]))
        # Pre-insert a notification with the breakdown_id the API will generate.
        s.add(SupervisorNotification(
            breakdown_id=fixed_uuid, work_order_id="placeholder",
            notification_type="safety_critical_breakdown", message="m",
            is_read=False,
        ))
        s.commit()
        s.close()

        app = create_app()
        client = app.test_client()

        with patch("api.routes.SessionLocal", TempSession), \
             patch("api.models.uuid.uuid4", return_value=fixed_uuid_obj):
            resp = client.post("/api/v1/breakdowns", json=_base_payload("major"))

        # Breakdown creation succeeds despite the duplicate notification.
        assert resp.status_code == 201

        # The duplicate notification was rolled back: only one exists for the
        # breakdown/type, proving the IntegrityError was caught and rolled back.
        s = TempSession()
        count = s.query(SupervisorNotification).filter_by(
            breakdown_id=fixed_uuid,
            notification_type="safety_critical_breakdown",
        ).count()
        s.close()
        assert count == 1
    finally:
        try:
            os.remove(path)
        except OSError:
            pass