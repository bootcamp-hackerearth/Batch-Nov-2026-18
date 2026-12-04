from datetime import datetime, timedelta, timezone

from models import Asset, RepairRecord, WorkOrder
from services.reporting import ReportService

PERIOD_START = datetime(2026, 12, 1, tzinfo=timezone.utc)
PERIOD_END = datetime(2026, 12, 31, 23, 59, tzinfo=timezone.utc)
DUE_BY = PERIOD_START


def make_asset(asset_id="A-001"):
    return Asset(asset_id, "Zone 1", "A", [], ["CAUSE-01"])


def make_work_order(wo_id, closed_at=None):
    return WorkOrder(
        wo_id=wo_id,
        request_id=f"REQ-{wo_id}",
        asset_id="A-001",
        status="closed" if closed_at else "new",
        skill_required="electrical",
        technician_id=None,
        lock_out_confirmed=False,
        lock_number=None,
        due_by=DUE_BY,
        closed_at=closed_at,
    )


def make_repair_record(wo_id, downtime_min, cause_code="CAUSE-01"):
    return RepairRecord(
        wo_id,
        cause_code,
        "Fixed",
        downtime_min,
        None,
        "T-001",
    )


def test_mttr_delegates():
    work_orders = [
        make_work_order(
            "WO-001",
            closed_at=datetime(2026, 12, 5, tzinfo=timezone.utc),
        ),
        make_work_order(
            "WO-002",
            closed_at=datetime(2026, 12, 6, tzinfo=timezone.utc),
        ),
    ]
    repair_records = [
        make_repair_record("WO-001", 30),
        make_repair_record("WO-002", 60),
    ]

    mttr = ReportService().mttr(
        work_orders,
        repair_records,
        [make_asset()],
        PERIOD_START,
        PERIOD_END,
    )

    assert mttr == 45


def test_repeat_failures_delegates():
    first_closed_at = datetime(2026, 12, 1, tzinfo=timezone.utc)
    second_closed_at = first_closed_at + timedelta(days=10)
    work_orders = [
        make_work_order("WO-001", closed_at=first_closed_at),
        make_work_order("WO-002", closed_at=second_closed_at),
    ]
    repair_records = [
        make_repair_record("WO-001", 30),
        make_repair_record("WO-002", 30),
    ]

    repeats = ReportService().repeat_failures(work_orders, repair_records)

    assert repeats == [repair_records[1]]
