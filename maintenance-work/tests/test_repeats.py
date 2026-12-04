from datetime import datetime, timedelta, timezone

from models import RepairRecord, WorkOrder
from reports.repeats import find_repeat_failures

BASE = datetime(2026, 12, 1, tzinfo=timezone.utc)
DUE_BY = BASE


def make_work_order(wo_id, asset_id="A-001", closed_at=None):
    return WorkOrder(
        wo_id=wo_id,
        request_id=f"REQ-{wo_id}",
        asset_id=asset_id,
        status="closed" if closed_at else "new",
        skill_required="electrical",
        technician_id=None,
        lock_out_confirmed=False,
        lock_number=None,
        due_by=DUE_BY,
        closed_at=closed_at,
    )


def make_repair_record(wo_id, cause_code="CAUSE-01"):
    return RepairRecord(
        wo_id=wo_id,
        cause_code=cause_code,
        action_taken="Fixed",
        downtime_min=30,
        root_cause_text=None,
        closed_by="T-001",
    )


def days(count):
    return BASE + timedelta(days=count)


def test_t06_finds_repeat_failure_within_window():
    work_orders = [
        make_work_order("WO-001", closed_at=days(0)),
        make_work_order("WO-002", closed_at=days(10)),
    ]
    repair_records = [
        make_repair_record("WO-001"),
        make_repair_record("WO-002"),
    ]

    repeats = find_repeat_failures(work_orders, repair_records)

    assert repeats == [repair_records[1]]


def test_repeat_failure_includes_thirty_day_boundary():
    work_orders = [
        make_work_order("WO-001", closed_at=days(0)),
        make_work_order("WO-002", closed_at=days(30)),
    ]
    repair_records = [
        make_repair_record("WO-001"),
        make_repair_record("WO-002"),
    ]

    repeats = find_repeat_failures(work_orders, repair_records)

    assert repeats == [repair_records[1]]


def test_repeat_failure_outside_window_is_ignored():
    work_orders = [
        make_work_order("WO-001", closed_at=days(0)),
        make_work_order("WO-002", closed_at=days(31)),
    ]
    repair_records = [
        make_repair_record("WO-001"),
        make_repair_record("WO-002"),
    ]

    assert find_repeat_failures(work_orders, repair_records) == []


def test_repeat_failure_requires_same_cause_code():
    work_orders = [
        make_work_order("WO-001", closed_at=days(0)),
        make_work_order("WO-002", closed_at=days(10)),
    ]
    repair_records = [
        make_repair_record("WO-001", "CAUSE-01"),
        make_repair_record("WO-002", "CAUSE-02"),
    ]

    assert find_repeat_failures(work_orders, repair_records) == []


def test_repeat_failure_requires_same_asset():
    work_orders = [
        make_work_order("WO-001", "A-001", days(0)),
        make_work_order("WO-002", "A-002", days(10)),
    ]
    repair_records = [
        make_repair_record("WO-001"),
        make_repair_record("WO-002"),
    ]

    assert find_repeat_failures(work_orders, repair_records) == []


def test_repeat_failure_ignores_work_order_without_closed_at():
    work_orders = [
        make_work_order("WO-001", closed_at=days(0)),
        make_work_order("WO-002"),
    ]
    repair_records = [
        make_repair_record("WO-001"),
        make_repair_record("WO-002"),
    ]

    assert find_repeat_failures(work_orders, repair_records) == []


def test_repeat_failure_ignores_repair_without_work_order():
    repair_records = [make_repair_record("WO-999")]

    assert find_repeat_failures([], repair_records) == []


def test_repeat_failure_sorts_records_by_closure_time():
    work_orders = [
        make_work_order("WO-001", closed_at=days(0)),
        make_work_order("WO-002", closed_at=days(10)),
    ]
    repair_records = [
        make_repair_record("WO-002"),
        make_repair_record("WO-001"),
    ]

    repeats = find_repeat_failures(work_orders, repair_records)

    assert repeats == [repair_records[0]]


def test_repeat_failure_reports_each_subsequent_occurrence():
    work_orders = [
        make_work_order("WO-001", closed_at=days(0)),
        make_work_order("WO-002", closed_at=days(10)),
        make_work_order("WO-003", closed_at=days(20)),
    ]
    repair_records = [
        make_repair_record("WO-001"),
        make_repair_record("WO-002"),
        make_repair_record("WO-003"),
    ]

    repeats = find_repeat_failures(work_orders, repair_records)

    assert repeats == [repair_records[1], repair_records[2]]


def test_repeat_failure_uses_last_seen_closure_after_gap():
    work_orders = [
        make_work_order("WO-001", closed_at=days(0)),
        make_work_order("WO-002", closed_at=days(40)),
        make_work_order("WO-003", closed_at=days(50)),
    ]
    repair_records = [
        make_repair_record("WO-001"),
        make_repair_record("WO-002"),
        make_repair_record("WO-003"),
    ]

    repeats = find_repeat_failures(work_orders, repair_records)

    assert repeats == [repair_records[2]]
