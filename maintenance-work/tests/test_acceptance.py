from api.db import db
from api.models import Asset, Technician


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
