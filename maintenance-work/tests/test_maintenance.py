import pytest

from api.app import create_app
from api.database import db
from api.models import Asset, Technician
from intake.priority import calculate_priority


@pytest.fixture()
def app_and_client():
  app = create_app("testing")
  with app.app_context():
    db.drop_all()
    db.create_all()

    assets = [
        Asset(
            asset_id="AST-HYD-1",
            name="Hydraulic Press A",
            asset_class="hydraulic",
            zone="Z1",
            criticality="A",
            energy_types=["hydraulic"],
            cause_codes=["SEAL_LEAK", "VALVE_FAULT"],
        ),
        Asset(
            asset_id="AST-MECH-1",
            name="Mechanical Stamping B",
            asset_class="mechanical",
            zone="Z1",
            criticality="B",
            energy_types=["mechanical"],
            cause_codes=["BEARING_WEAR", "MISALIGNMENT"],
        ),
        Asset(
            asset_id="AST-ELEC-1",
            name="Electrical Drive C",
            asset_class="electrical",
            zone="Z2",
            criticality="B",
            energy_types=["electrical"],
            cause_codes=["DRIVE_TRIP", "SENSOR_FAULT"],
        ),
        Asset(
            asset_id="AST-NONE-1",
            name="Unpowered Conveyor D",
            asset_class="mechanical",
            zone="Z2",
            criticality="C",
            energy_types=[],
            cause_codes=["BELT_SLIP"],
        ),
    ]
    techs = [
        Technician(
            tech_id="TECH-HYD-A",
            skills=["hydraulic"],
            zone="Z1",
            shift="A",
            on_call=False,
        ),
        Technician(
            tech_id="TECH-MECH-A",
            skills=["mechanical"],
            zone="Z1",
            shift="A",
            on_call=False,
        ),
        Technician(
            tech_id="TECH-ELEC-B",
            skills=["electrical"],
            zone="Z2",
            shift="B",
            on_call=True,
        ),
    ]
    db.session.add_all(assets + techs)
    db.session.commit()

    client = app.test_client()
    yield app, client

    db.session.remove()
    db.drop_all()


def _create_breakdown(
    client, asset_id="AST-HYD-1", safety="none", prod="none", symptom="Leak"
):
  return client.post(
      "/api/v1/breakdowns",
      json={
          "asset_id": asset_id,
          "reported_by": "OP-01",
          "symptom": symptom,
          "safety_impact": safety,
          "production_impact": prod,
      },
  )


def _full_lifecycle(
    client,
    asset_id="AST-HYD-1",
    safety="minor",
    prod="partial",
    cause_code="SEAL_LEAK",
    downtime_min=40,
    root_cause="Wear",
):
  r_bd = _create_breakdown(
      client, asset_id=asset_id, safety=safety, prod=prod
  )
  assert r_bd.status_code == 201
  wo_id = r_bd.get_json()["wo_id"]

  r_assign = client.post(
      f"/api/v1/work-orders/{wo_id}/assign", json={"shift": "A"}
  )
  assert r_assign.status_code == 200

  r_start = client.post(
      f"/api/v1/work-orders/{wo_id}/start",
      json={"lock_out_confirmed": True, "lock_number": "LOTO-01"},
  )
  assert r_start.status_code == 200

  r_part = client.post(
      f"/api/v1/work-orders/{wo_id}/parts",
      json={"part_no": "PRT-01", "qty": 1, "unit_cost": 25.0},
  )
  assert r_part.status_code == 201

  r_comp = client.post(
      f"/api/v1/work-orders/{wo_id}/complete",
      json={"action_taken": "Replaced seal"},
  )
  assert r_comp.status_code == 200

  payload = {
      "cause_code": cause_code,
      "action_taken": "Replaced seal",
      "downtime_min": downtime_min,
      "closed_by": "SUP-01",
  }
  if root_cause is not None:
    payload["root_cause_text"] = root_cause

  r_close = client.post(f"/api/v1/work-orders/{wo_id}/close", json=payload)
  assert r_close.status_code == 200
  return wo_id


# 1. Health & Intake (T-01)
def test_01_health_endpoint(app_and_client):
  _, client = app_and_client
  res = client.get("/api/v1/health")
  assert res.status_code == 200


def test_02_t01_create_breakdown_creates_new_work_order(app_and_client):
  _, client = app_and_client
  res = _create_breakdown(client, safety="none", prod="partial")
  assert res.status_code == 201
  data = res.get_json()
  assert "wo_id" in data
  assert "request_id" in data
  assert "priority" in data
  assert "due_by" in data


def test_03_breakdown_missing_required_fields_400(app_and_client):
  _, client = app_and_client
  res = client.post("/api/v1/breakdowns", json={"asset_id": "AST-HYD-1"})
  assert res.status_code == 400


def test_04_breakdown_unknown_asset_404(app_and_client):
  _, client = app_and_client
  res = _create_breakdown(client, asset_id="AST-DOES-NOT-EXIST")
  assert res.status_code == 404


def test_05_breakdown_symptom_over_500_chars_422(app_and_client):
  _, client = app_and_client
  res = _create_breakdown(client, symptom="x" * 501)
  assert res.status_code == 422


def test_06_breakdown_invalid_impact_value_422(app_and_client):
  _, client = app_and_client
  res = client.post(
      "/api/v1/breakdowns",
      json={
          "asset_id": "AST-HYD-1",
          "reported_by": "OP-01",
          "symptom": "Bad impact",
          "safety_impact": "catastrophic",
          "production_impact": "none",
      },
  )
  assert res.status_code == 422


# 2. Priority & SLA Matrix (T-02)
def test_07_t02_priority_p1_major_safety_sla_30m(app_and_client):
  _, client = app_and_client
  res = _create_breakdown(client, safety="major", prod="none")
  assert res.status_code == 201
  data = res.get_json()
  assert data["priority"] == "P1"
  assert data["due_by"] is not None


def test_08_t02_priority_p1_line_down_production_loss(app_and_client):
  _, client = app_and_client
  res = _create_breakdown(client, safety="none", prod="line_down")
  assert res.status_code == 201
  assert res.get_json()["priority"] == "P1"


def test_09_t02_priority_p2_critical_a_partial(app_and_client):
  _, client = app_and_client
  res = _create_breakdown(
      client, asset_id="AST-HYD-1", safety="minor", prod="partial"
  )
  assert res.status_code == 201
  data = res.get_json()
  assert data["priority"] == "P2"
  assert data["due_by"] is not None


def test_10_t02_priority_p3_standard(app_and_client):
  _, client = app_and_client
  res = _create_breakdown(
      client, asset_id="AST-MECH-1", safety="none", prod="none"
  )
  assert res.status_code == 201
  assert res.get_json()["priority"] == "P3"


def test_11_t02_priority_p4_low_impact(app_and_client):
  _, _ = app_and_client
  assert calculate_priority("none", "minimal", "C") == "P4"


# 3. Dispatch & Technician Matching (T-03)
def test_12_t03_assign_matching_skill_and_shift(app_and_client):
  _, client = app_and_client
  wo_id = _create_breakdown(client, asset_id="AST-HYD-1").get_json()["wo_id"]
  res = client.post(f"/api/v1/work-orders/{wo_id}/assign", json={"shift": "A"})
  assert res.status_code == 200
  assert res.get_json()["technician_id"] == "TECH-HYD-A"
  assert res.get_json()["status"] == "assigned"


def test_13_t03_assign_no_qualified_tech_409(app_and_client):
  _, client = app_and_client
  wo_id = _create_breakdown(client, asset_id="AST-ELEC-1").get_json()["wo_id"]
  res = client.post(f"/api/v1/work-orders/{wo_id}/assign", json={"shift": "A"})
  assert res.status_code == 409


def test_14_assign_missing_work_order_404(app_and_client):
  _, client = app_and_client
  res = client.post(
      "/api/v1/work-orders/WO-UNKNOWN/assign", json={"shift": "A"}
  )
  assert res.status_code == 404


# 4. LOTO Start Guard (T-04)
def test_15_t04_start_without_loto_on_energy_asset_422(app_and_client):
  _, client = app_and_client
  wo_id = _create_breakdown(client, asset_id="AST-HYD-1").get_json()["wo_id"]
  client.post(f"/api/v1/work-orders/{wo_id}/assign", json={"shift": "A"})
  res = client.post(
      f"/api/v1/work-orders/{wo_id}/start", json={"lock_out_confirmed": False}
  )
  assert res.status_code == 422


def test_16_t04_start_missing_lock_number_422(app_and_client):
  _, client = app_and_client
  wo_id = _create_breakdown(client, asset_id="AST-HYD-1").get_json()["wo_id"]
  client.post(f"/api/v1/work-orders/{wo_id}/assign", json={"shift": "A"})
  res = client.post(
      f"/api/v1/work-orders/{wo_id}/start", json={"lock_out_confirmed": True}
  )
  assert res.status_code == 422


def test_17_t04_start_with_loto_succeeds_200(app_and_client):
  _, client = app_and_client
  wo_id = _create_breakdown(client, asset_id="AST-HYD-1").get_json()["wo_id"]
  client.post(f"/api/v1/work-orders/{wo_id}/assign", json={"shift": "A"})
  res = client.post(
      f"/api/v1/work-orders/{wo_id}/start",
      json={"lock_out_confirmed": True, "lock_number": "LOTO-77"},
  )
  assert res.status_code == 200
  assert res.get_json()["status"] == "in_progress"


def test_18_t04_start_unpowered_asset_without_loto_200(app_and_client):
  _, client = app_and_client
  wo_id = _create_breakdown(client, asset_id="AST-NONE-1").get_json()["wo_id"]
  client.post(f"/api/v1/work-orders/{wo_id}/assign", json={"shift": "A"})
  res = client.post(
      f"/api/v1/work-orders/{wo_id}/start", json={"lock_out_confirmed": False}
  )
  assert res.status_code == 200


# 5. Spare Parts Issuance (T-05)
def test_19_t05_issue_part_valid_qty_201(app_and_client):
  _, client = app_and_client
  wo_id = _create_breakdown(client, asset_id="AST-HYD-1").get_json()["wo_id"]
  res = client.post(
      f"/api/v1/work-orders/{wo_id}/parts",
      json={"part_no": "SEAL-01", "qty": 2, "unit_cost": 15.0},
  )
  assert res.status_code == 201


def test_20_t05_issue_part_zero_or_negative_qty_422(app_and_client):
  _, client = app_and_client
  wo_id = _create_breakdown(client, asset_id="AST-HYD-1").get_json()["wo_id"]
  res = client.post(
      f"/api/v1/work-orders/{wo_id}/parts",
      json={"part_no": "SEAL-01", "qty": 0, "unit_cost": 15.0},
  )
  assert res.status_code == 422


# 6. Completion & Closure Rules (T-06)
def test_21_t06_close_before_complete_422(app_and_client):
  _, client = app_and_client
  wo_id = _create_breakdown(client, asset_id="AST-HYD-1").get_json()["wo_id"]
  client.post(f"/api/v1/work-orders/{wo_id}/assign", json={"shift": "A"})
  client.post(
      f"/api/v1/work-orders/{wo_id}/start",
      json={"lock_out_confirmed": True, "lock_number": "LOTO-09"},
  )
  res = client.post(
      f"/api/v1/work-orders/{wo_id}/close",
      json={"cause_code": "SEAL_LEAK", "downtime_min": 20, "closed_by": "SUP-01"},
  )
  assert res.status_code == 422


def test_22_t06_close_p1_missing_root_cause_422(app_and_client):
  _, client = app_and_client
  r_bd = _create_breakdown(client, asset_id="AST-HYD-1", safety="major")
  wo_id = r_bd.get_json()["wo_id"]
  client.post(f"/api/v1/work-orders/{wo_id}/assign", json={"shift": "A"})
  client.post(
      f"/api/v1/work-orders/{wo_id}/start",
      json={"lock_out_confirmed": True, "lock_number": "LOTO-10"},
  )
  client.post(
      f"/api/v1/work-orders/{wo_id}/complete", json={"action_taken": "Fixed"}
  )
  res = client.post(
      f"/api/v1/work-orders/{wo_id}/close",
      json={"cause_code": "SEAL_LEAK", "downtime_min": 25, "closed_by": "SUP-01"},
  )
  assert res.status_code == 422


def test_23_t06_close_invalid_cause_code_422(app_and_client):
  _, client = app_and_client
  wo_id = _create_breakdown(client, asset_id="AST-HYD-1").get_json()["wo_id"]
  client.post(f"/api/v1/work-orders/{wo_id}/assign", json={"shift": "A"})
  client.post(
      f"/api/v1/work-orders/{wo_id}/start",
      json={"lock_out_confirmed": True, "lock_number": "LOTO-11"},
  )
  client.post(
      f"/api/v1/work-orders/{wo_id}/complete", json={"action_taken": "Fixed"}
  )
  res = client.post(
      f"/api/v1/work-orders/{wo_id}/close",
      json={"cause_code": "BAD_CODE", "downtime_min": 25, "closed_by": "SUP-01"},
  )
  assert res.status_code == 422


def test_24_t06_close_negative_downtime_422(app_and_client):
  _, client = app_and_client
  wo_id = _create_breakdown(client, asset_id="AST-HYD-1").get_json()["wo_id"]
  client.post(f"/api/v1/work-orders/{wo_id}/assign", json={"shift": "A"})
  client.post(
      f"/api/v1/work-orders/{wo_id}/start",
      json={"lock_out_confirmed": True, "lock_number": "LOTO-12"},
  )
  client.post(
      f"/api/v1/work-orders/{wo_id}/complete", json={"action_taken": "Fixed"}
  )
  res = client.post(
      f"/api/v1/work-orders/{wo_id}/close",
      json={
          "cause_code": "SEAL_LEAK",
          "downtime_min": -5,
          "closed_by": "SUP-01",
      },
  )
  assert res.status_code == 422


def test_25_t06_full_lifecycle_closes_work_order(app_and_client):
  _, client = app_and_client
  wo_id = _full_lifecycle(
      client, asset_id="AST-HYD-1", cause_code="SEAL_LEAK", downtime_min=40
  )
  res = client.get("/api/v1/work-orders?status=closed")
  assert res.status_code == 200
  ids = [item["wo_id"] for item in res.get_json()]
  assert wo_id in ids


# 7. MTTR & Repeat Failure Reporting (T-07, T-08)
def test_26_t07_mttr_calculation_across_closed_work_orders(app_and_client):
  _, client = app_and_client
  _full_lifecycle(
      client, asset_id="AST-HYD-1", cause_code="SEAL_LEAK", downtime_min=30
  )
  _full_lifecycle(
      client, asset_id="AST-HYD-1", cause_code="VALVE_FAULT", downtime_min=90
  )
  res = client.get("/api/v1/reports/mttr")
  assert res.status_code == 200
  body = res.get_json()
  assert float(body["mttr_min"]) == pytest.approx(60.0)
  assert body["count"] == 2


def test_27_t07_mttr_filter_by_asset_class(app_and_client):
  _, client = app_and_client
  _full_lifecycle(
      client, asset_id="AST-HYD-1", cause_code="SEAL_LEAK", downtime_min=50
  )
  res = client.get("/api/v1/reports/mttr?asset_class=hydraulic")
  assert res.status_code == 200
  assert res.get_json()["count"] == 1


def test_28_t08_repeat_failures_grouped_within_30_days(app_and_client):
  _, client = app_and_client
  _full_lifecycle(
      client, asset_id="AST-HYD-1", cause_code="SEAL_LEAK", downtime_min=20
  )
  _full_lifecycle(
      client, asset_id="AST-HYD-1", cause_code="SEAL_LEAK", downtime_min=30
  )
  res = client.get("/api/v1/reports/repeats?days=30")
  assert res.status_code == 200
  groups = res.get_json()
  matching = [
      g
      for g in groups
      if g.get("asset_id") == "AST-HYD-1" and g.get("cause_code") == "SEAL_LEAK"
  ]
  assert len(matching) == 1
  assert len(matching[0]["wo_ids"]) >= 2


def test_29_t08_repeat_failures_invalid_days_422(app_and_client):
  _, client = app_and_client
  res = client.get("/api/v1/reports/repeats?days=0")
  assert res.status_code == 422