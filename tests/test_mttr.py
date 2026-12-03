from datetime import datetime, timezone

from models import Asset, RepairRecord, WorkOrder
from reports.mttr import calculate_mttr

PERIOD_START = datetime(2026, 12, 1, tzinfo=timezone.utc)
PERIOD_END = datetime(2026, 12, 31, 23, 59, tzinfo=timezone.utc)
DUE_BY = datetime(2026, 12, 1, tzinfo=timezone.utc)


def make_asset(asset_id="A-001"):
    return Asset(asset_id, "Zone 1", "A", [], ["CAUSE-01"])


def make_work_order(
    wo_id,
    asset_id="A-001",
    status="closed",
    closed_at=None,
):
    return WorkOrder(
        wo_id=wo_id,
        request_id=f"REQ-{wo_id}",
        asset_id=asset_id,
        status=status,
        skill_required="electrical",
        technician_id=None,
        lock_out_confirmed=False,
        lock_number=None,
        due_by=DUE_BY,
        closed_at=closed_at,
    )


def make_repair_record(wo_id, downtime_min, cause_code="CAUSE-01"):
    return RepairRecord(
        wo_id=wo_id,
        cause_code=cause_code,
        action_taken="Fixed",
        downtime_min=downtime_min,
        root_cause_text=None,
        closed_by="T-001",
    )


def test_t05_mttr_averages_closed_work_order_downtime():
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

    assert (
        calculate_mttr(
            work_orders,
            repair_records,
            [make_asset()],
            PERIOD_START,
            PERIOD_END,
        )
        == 45
    )


def test_mttr_returns_zero_without_closed_work_orders():
    assert (
        calculate_mttr(
            [],
            [],
            [make_asset()],
            PERIOD_START,
            PERIOD_END,
        )
        == 0
    )


def test_mttr_ignores_work_orders_not_closed():
    work_orders = [
        make_work_order(
            "WO-001",
            status="in_progress",
            closed_at=datetime(2026, 12, 5, tzinfo=timezone.utc),
        )
    ]
    repair_records = [make_repair_record("WO-001", 30)]

    assert (
        calculate_mttr(
            work_orders,
            repair_records,
            [make_asset()],
            PERIOD_START,
            PERIOD_END,
        )
        == 0
    )


def test_mttr_ignores_work_orders_outside_period():
    work_orders = [
        make_work_order(
            "WO-001",
            closed_at=datetime(2026, 11, 30, tzinfo=timezone.utc),
        )
    ]
    repair_records = [make_repair_record("WO-001", 30)]

    assert (
        calculate_mttr(
            work_orders,
            repair_records,
            [make_asset()],
            PERIOD_START,
            PERIOD_END,
        )
        == 0
    )


def test_mttr_ignores_assets_not_in_report_scope():
    work_orders = [
        make_work_order(
            "WO-001",
            asset_id="A-999",
            closed_at=datetime(2026, 12, 5, tzinfo=timezone.utc),
        )
    ]
    repair_records = [make_repair_record("WO-001", 30)]

    assert (
        calculate_mttr(
            work_orders,
            repair_records,
            [make_asset()],
            PERIOD_START,
            PERIOD_END,
        )
        == 0
    )


def test_mttr_counts_closed_work_orders_without_repair_records():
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
    repair_records = [make_repair_record("WO-001", 30)]

    assert (
        calculate_mttr(
            work_orders,
            repair_records,
            [make_asset()],
            PERIOD_START,
            PERIOD_END,
        )
        == 15
    )


def test_mttr_includes_period_boundaries():
    work_orders = [
        make_work_order("WO-001", closed_at=PERIOD_START),
        make_work_order("WO-002", closed_at=PERIOD_END),
    ]
    repair_records = [
        make_repair_record("WO-001", 10),
        make_repair_record("WO-002", 20),
    ]

    assert (
        calculate_mttr(
            work_orders,
            repair_records,
            [make_asset()],
            PERIOD_START,
            PERIOD_END,
        )
        == 15
    )
