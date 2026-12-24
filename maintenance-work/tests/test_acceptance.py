from datetime import datetime, timedelta, timezone
from decimal import Decimal
from api.db import db
from api.models import Asset, BreakdownRequest, RepairRecord, Technician, WorkOrder
from reports.asset_status import get_latest_work_order_per_asset, get_overdue_assets
from sla.monitor import check_sla_breaches
from workorders.parts import SPARE_STOCK, get_remaining_stock, get_work_order_parts_cost


def test_t01_priority_matrix(client):
    db.session.add(
        Asset(
            asset_id="A-01",
            zone="Z1",
            criticality="B",
            energy_types=["mechanical"],
            cause_codes=["BEARING"],
        )
    )
    db.session.commit()

    res = client.post(
        "/api/v1/breakdowns",
        json={
            "asset_id": "A-01",
            "reported_by": "op1",
            "symptom": "guard loose",
            "safety_impact": "major",
            "production_impact": "none",
        },
    )
    assert res.status_code == 201
    assert res.get_json()["priority"] == "P1"


def test_t02_dispatch(client):
    db.session.add_all(
        [
            Asset(
                asset_id="A-02",
                zone="Z1",
                criticality="B",
                energy_types=["mechanical"],
                cause_codes=["BEARING"],
            ),
            Technician(tech_id="T-ELEC", skills=["electrical"], zone="Z1", shift="A", on_call=False),
            Technician(tech_id="T-MECH", skills=["mechanical"], zone="Z1", shift="A", on_call=False),
        ]
    )
    db.session.commit()

    wo_id = client.post(
        "/api/v1/breakdowns",
        json={
            "asset_id": "A-02",
            "reported_by": "op1",
            "symptom": "belt snapped",
            "safety_impact": "minor",
            "production_impact": "none",
        },
    ).get_json()["wo_id"]

    res = client.post(f"/api/v1/work-orders/{wo_id}/assign", json={})
    assert res.status_code == 200
    assert res.get_json()["technician_id"] == "T-MECH"


def test_dispatch_enforces_current_shift_and_p1_on_call_fallback(client):
    db.session.add_all(
        [
            Asset(
                asset_id="A-SHF",
                zone="Z1",
                criticality="B",
                energy_types=["mechanical"],
                cause_codes=["BEARING"],
            ),
            Technician(tech_id="T-OFF", skills=["mechanical"], zone="Z1", shift="B", on_call=False),
            Technician(tech_id="T-CALL", skills=["mechanical"], zone="Z1", shift="C", on_call=True),
        ]
    )
    db.session.commit()

    # Non-P1 (P2): no shift A tech available -> must return 409, not assign off-shift T-OFF
    wo_p2 = client.post(
        "/api/v1/breakdowns",
        json={
            "asset_id": "A-SHF",
            "reported_by": "op1",
            "symptom": "belt worn",
            "safety_impact": "minor",
            "production_impact": "none",
        },
    ).get_json()["wo_id"]
    r_p2 = client.post(f"/api/v1/work-orders/{wo_p2}/assign", json={})
    assert r_p2.status_code == 409

    # P1: no shift A tech available -> falls back to on-call technician T-CALL
    wo_p1 = client.post(
        "/api/v1/breakdowns",
        json={
            "asset_id": "A-SHF",
            "reported_by": "op1",
            "symptom": "safety guard off",
            "safety_impact": "major",
            "production_impact": "none",
        },
    ).get_json()["wo_id"]
    r_p1 = client.post(f"/api/v1/work-orders/{wo_p1}/assign", json={})
    assert r_p1.status_code == 200
    assert r_p1.get_json()["technician_id"] == "T-CALL"


def test_manual_tech_id_enforces_shift(client):
    db.session.add_all(
        [
            Asset(
                asset_id="A-MAN",
                zone="Z1",
                criticality="B",
                energy_types=["mechanical"],
                cause_codes=["BEARING"],
            ),
            Technician(tech_id="T-C", skills=["mechanical"], zone="Z1", shift="C", on_call=False),
            Technician(tech_id="T-A", skills=["mechanical"], zone="Z1", shift="A", on_call=False),
        ]
    )
    db.session.commit()

    wo_id = client.post(
        "/api/v1/breakdowns",
        json={
            "asset_id": "A-MAN",
            "reported_by": "op1",
            "symptom": "noise",
            "safety_impact": "minor",
            "production_impact": "none",
        },
    ).get_json()["wo_id"]

    r_off = client.post(f"/api/v1/work-orders/{wo_id}/assign", json={"tech_id": "T-C", "shift": "A"})
    assert r_off.status_code == 409

    r_on = client.post(f"/api/v1/work-orders/{wo_id}/assign", json={"tech_id": "T-A", "shift": "A"})
    assert r_on.status_code == 200
    assert r_on.get_json()["technician_id"] == "T-A"


def test_t03_lockout(client):
    db.session.add_all(
        [
            Asset(
                asset_id="A-03",
                zone="Z1",
                criticality="B",
                energy_types=["mechanical"],
                cause_codes=["BEARING"],
            ),
            Technician(tech_id="T-MECH", skills=["mechanical"], zone="Z1", shift="A", on_call=False),
        ]
    )
    db.session.commit()

    wo_id = client.post(
        "/api/v1/breakdowns",
        json={
            "asset_id": "A-03",
            "reported_by": "op1",
            "symptom": "vibration",
            "safety_impact": "minor",
            "production_impact": "none",
        },
    ).get_json()["wo_id"]
    client.post(f"/api/v1/work-orders/{wo_id}/assign", json={})

    res = client.post(f"/api/v1/work-orders/{wo_id}/start", json={"lock_out_confirmed": False})
    assert res.status_code == 422


def test_t04_close_without_record(client):
    db.session.add_all(
        [
            Asset(
                asset_id="A-04",
                zone="Z1",
                criticality="B",
                energy_types=["mechanical"],
                cause_codes=["BEARING"],
            ),
            Technician(tech_id="T-MECH", skills=["mechanical"], zone="Z1", shift="A", on_call=False),
        ]
    )
    db.session.commit()

    wo_id = client.post(
        "/api/v1/breakdowns",
        json={
            "asset_id": "A-04",
            "reported_by": "op1",
            "symptom": "noise",
            "safety_impact": "none",
            "production_impact": "none",
        },
    ).get_json()["wo_id"]
    client.post(f"/api/v1/work-orders/{wo_id}/assign", json={})
    client.post(
        f"/api/v1/work-orders/{wo_id}/start",
        json={"lock_out_confirmed": True, "lock_number": "LOTO-01"},
    )
    client.post(f"/api/v1/work-orders/{wo_id}/complete", json={"action_taken": "Tightened bolts"})

    res = client.post(f"/api/v1/work-orders/{wo_id}/close", json={})
    assert res.status_code == 422


def test_complete_persists_action_taken_for_close(client):
    db.session.add_all(
        [
            Asset(
                asset_id="A-ACT",
                zone="Z1",
                criticality="B",
                energy_types=["mechanical"],
                cause_codes=["BEARING"],
            ),
            Technician(tech_id="T-ACT", skills=["mechanical"], zone="Z1", shift="A", on_call=False),
        ]
    )
    db.session.commit()

    wo_id = client.post(
        "/api/v1/breakdowns",
        json={
            "asset_id": "A-ACT",
            "reported_by": "op1",
            "symptom": "grinding",
            "safety_impact": "none",
            "production_impact": "none",
        },
    ).get_json()["wo_id"]
    client.post(f"/api/v1/work-orders/{wo_id}/assign", json={})
    client.post(
        f"/api/v1/work-orders/{wo_id}/start",
        json={"lock_out_confirmed": True, "lock_number": "LOTO-99"},
    )
    r_comp = client.post(
        f"/api/v1/work-orders/{wo_id}/complete",
        json={"action_taken": "Replaced worn bearing"},
    )
    assert r_comp.status_code == 200

    # Verify action_taken is stored in DB, not memory
    db.session.expire_all()
    assert db.session.get(WorkOrder, wo_id).action_taken == "Replaced worn bearing"

    r_close = client.post(
        f"/api/v1/work-orders/{wo_id}/close",
        json={"cause_code": "BEARING", "downtime_min": 45},
    )
    assert r_close.status_code == 200
    assert db.session.get(RepairRecord, wo_id).action_taken == "Replaced worn bearing"


def _add_closed_wo(asset_id, req_id, wo_id, cause_code, downtime_min, closed_at):
    db.session.add(
        BreakdownRequest(
            request_id=req_id,
            asset_id=asset_id,
            reported_by="op1",
            symptom="fault",
            safety_impact="none",
            production_impact="none",
            priority="P3",
            created_at=closed_at,
        )
    )
    db.session.add(
        WorkOrder(
            wo_id=wo_id,
            request_id=req_id,
            asset_id=asset_id,
            status="closed",
            skill_required="mechanical",
            due_by=closed_at,
            closed_at=closed_at,
        )
    )
    db.session.add(
        RepairRecord(
            wo_id=wo_id,
            cause_code=cause_code,
            action_taken="repaired",
            downtime_min=downtime_min,
            closed_by="T-MECH",
        )
    )


def test_t05_mttr(client):
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    db.session.add(
        Asset(
            asset_id="A-05",
            zone="Z1",
            criticality="B",
            energy_types=["mechanical"],
            cause_codes=["BEARING"],
        )
    )
    for i, mins in enumerate([30, 90, 60], start=1):
        _add_closed_wo("A-05", f"req-{i}", f"wo-{i}", "BEARING", mins, now)
    db.session.commit()

    res = client.get("/api/v1/reports/mttr")
    assert res.status_code == 200
    assert res.get_json() == {"mttr_min": 60, "count": 3}


def test_t06_repeat_failure(client):
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    db.session.add(
        Asset(
            asset_id="A-06",
            zone="Z1",
            criticality="B",
            energy_types=["mechanical"],
            cause_codes=["BEARING"],
        )
    )
    _add_closed_wo("A-06", "req-r1", "wo-r1", "BEARING", 45, now - timedelta(days=20))
    _add_closed_wo("A-06", "req-r2", "wo-r2", "BEARING", 30, now)
    db.session.commit()

    res = client.get("/api/v1/reports/repeats?days=30")
    assert res.status_code == 200
    repeats = res.get_json()
    assert len(repeats) == 1
    assert repeats[0]["asset_id"] == "A-06"
    assert repeats[0]["cause_code"] == "BEARING"
    assert set(repeats[0]["wo_ids"]) == {"wo-r1", "wo-r2"}


def test_t07_sla_notification(client):
    db.session.add(
        Asset(
            asset_id="A-07",
            zone="Z1",
            criticality="B",
            energy_types=["mechanical"],
            cause_codes=["BEARING"],
        )
    )
    db.session.commit()

    wo_id = client.post(
        "/api/v1/breakdowns",
        json={
            "asset_id": "A-07",
            "reported_by": "op1",
            "symptom": "emergency stop",
            "safety_impact": "major",
            "production_impact": "none",
        },
    ).get_json()["wo_id"]

    sent = []
    future = datetime.now(timezone.utc).replace(tzinfo=None) + timedelta(minutes=31)
    check_sla_breaches(now=future, notify=lambda wid, level: sent.append((wid, level)))
    assert (wo_id, "P1_breach") in sent


def test_t08_parts_consumption(client, monkeypatch):
    monkeypatch.setitem(SPARE_STOCK, "BRG-100", 10)
    monkeypatch.setitem(SPARE_STOCK, "SEAL-200", 5)

    db.session.add_all(
        [
            Asset(
                asset_id="A-08",
                zone="Z1",
                criticality="B",
                energy_types=["mechanical"],
                cause_codes=["BEARING"],
            ),
            Technician(tech_id="T-MECH", skills=["mechanical"], zone="Z1", shift="A", on_call=False),
        ]
    )
    db.session.commit()

    wo_id = client.post(
        "/api/v1/breakdowns",
        json={
            "asset_id": "A-08",
            "reported_by": "op1",
            "symptom": "oil leak",
            "safety_impact": "minor",
            "production_impact": "none",
        },
    ).get_json()["wo_id"]

    # Rejected while status is 'new'
    r_new = client.post(
        f"/api/v1/work-orders/{wo_id}/parts",
        json={"part_no": "BRG-100", "qty": 1, "unit_cost": 50.00},
    )
    assert r_new.status_code == 409

    client.post(f"/api/v1/work-orders/{wo_id}/assign", json={})
    client.post(
        f"/api/v1/work-orders/{wo_id}/start",
        json={"lock_out_confirmed": True, "lock_number": "LOTO-08"},
    )

    r1 = client.post(
        f"/api/v1/work-orders/{wo_id}/parts",
        json={"part_no": "BRG-100", "qty": 2, "unit_cost": 50.00},
    )
    r2 = client.post(
        f"/api/v1/work-orders/{wo_id}/parts",
        json={"part_no": "SEAL-200", "qty": 1, "unit_cost": 25.50},
    )
    r_over = client.post(
        f"/api/v1/work-orders/{wo_id}/parts",
        json={"part_no": "BRG-100", "qty": 999999, "unit_cost": 50.00},
    )
    r_unknown = client.post(
        f"/api/v1/work-orders/{wo_id}/parts",
        json={"part_no": "UNKNOWN-999", "qty": 1, "unit_cost": 10.00},
    )
    assert r1.status_code == 201
    assert r1.get_json()["remaining_stock"] == 8
    assert r2.status_code == 201
    assert r2.get_json()["remaining_stock"] == 4
    assert r_over.status_code == 422
    assert r_unknown.status_code == 422
    assert get_remaining_stock("BRG-100") == 8
    assert get_remaining_stock("SEAL-200") == 4
    assert get_work_order_parts_cost(wo_id) == Decimal("125.50")

    # Rejected after work order is closed
    client.post(f"/api/v1/work-orders/{wo_id}/complete", json={"action_taken": "Replaced bearing and seal"})
    client.post(
        f"/api/v1/work-orders/{wo_id}/close",
        json={"cause_code": "BEARING", "downtime_min": 40, "root_cause_text": "Wear"},
    )
    r_closed = client.post(
        f"/api/v1/work-orders/{wo_id}/parts",
        json={"part_no": "BRG-100", "qty": 1, "unit_cost": 50.00},
    )
    assert r_closed.status_code == 409


def test_asset_latest_and_overdue_subqueries(client):
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    db.session.add(
        Asset(
            asset_id="A-09",
            zone="Z1",
            criticality="A",
            energy_types=["mechanical"],
            cause_codes=["BEARING"],
        )
    )
    _add_closed_wo("A-09", "req-old", "wo-old", "BEARING", 20, now - timedelta(days=5))
    db.session.add(
        BreakdownRequest(
            request_id="req-new",
            asset_id="A-09",
            reported_by="op1",
            symptom="overdue",
            safety_impact="major",
            production_impact="none",
            priority="P1",
            created_at=now - timedelta(hours=2),
        )
    )
    db.session.add(
        WorkOrder(
            wo_id="wo-new",
            request_id="req-new",
            asset_id="A-09",
            status="new",
            skill_required="mechanical",
            due_by=now - timedelta(hours=1),
        )
    )
    db.session.commit()

    latest = get_latest_work_order_per_asset()
    assert len(latest) == 1
    assert latest[0]["wo_id"] == "wo-new"

    overdue = get_overdue_assets(now=now)
    assert [a["asset_id"] for a in overdue] == ["A-09"]
