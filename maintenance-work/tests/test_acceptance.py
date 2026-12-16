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
