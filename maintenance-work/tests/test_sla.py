from datetime import datetime, timedelta
from types import SimpleNamespace

from sla.monitor import check_sla


def test_p1_sla_notification():
    now = datetime.now()
    work_order = SimpleNamespace(
        wo_id="WO001",
        started_at=None,
        due_by=now - timedelta(minutes=1)
    )
    request = SimpleNamespace(priority="P1")

    result = check_sla(work_order, request, now)

    assert result is not None
    assert "P1" in result


def test_p2_sla_notification():
    now = datetime.now()
    work_order = SimpleNamespace(
        wo_id="WO002",
        started_at=None,
        due_by=now - timedelta(minutes=1)
    )
    request = SimpleNamespace(priority="P2")

    result = check_sla(work_order, request, now)

    assert result is not None
    assert "P2" in result