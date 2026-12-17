from datetime import datetime, timedelta, timezone
from app import create_app
from app.extensions import db
from app.models import BreakdownRequest, RepairRecord, WorkOrder


def test_tdd_acceptance_and_negative_boundary_cases():
  flask_app = create_app("test")
  with flask_app.app_context():
    db.create_all()
    try:
      client = flask_app.test_client()

      # 400: Missing required fields
      assert (
          client.post("/api/v1/assets", json={"name": "Incomplete"}).status_code
          == 400
      )
      assert (
          client.post(
              "/api/v1/breakdowns", json={"symptom": "Missing fields"}
          ).status_code
          == 400
      )

      # Create mechanical asset with cause codes + technicians
      asset_res = client.post(
          "/api/v1/assets",
          json={
              "asset_id": "AST-MECH-1",
              "name": "Press 1",
              "asset_class": "mechanical",
              "zone": "Z1",
              "criticality": "B",
              "energy_types": ["mechanical"],
              "cause_codes": ["BEARING_WEAR", "SEAL_LEAK"],
          },
      )
      assert asset_res.status_code == 201

      t_skilled_z1 = client.post(
          "/api/v1/technicians",
          json={
              "tech_id": "TECH-1",
              "skills": ["mechanical"],
              "zone": "Z1",
              "shift": "A",
          },
      ).get_json()
      t_other_zone = client.post(
          "/api/v1/technicians",
          json={
              "tech_id": "TECH-2",
              "skills": ["mechanical"],
              "zone": "Z2",
              "shift": "A",
          },
      ).get_json()

      # 422: symptom > 500 chars
      assert (
          client.post(
              "/api/v1/breakdowns",
              json={
                  "asset_id": "AST-MECH-1",
                  "reported_by": "OP-1",
                  "symptom": "x" * 501,
                  "safety_impact": "none",
                  "production_impact": "none",
              },
          ).status_code
          == 422
      )

      # T-01: Priority matrix (safety major, production none, criticality B -> P1)
      bd1 = client.post(
          "/api/v1/breakdowns",
          json={
              "asset_id": "AST-MECH-1",
              "reported_by": "OP-1",
              "symptom": "Guard interlock fault",
              "safety_impact": "major",
              "production_impact": "none",
          },
      )
      assert bd1.status_code == 201
      bd1_data = bd1.get_json()
      assert bd1_data["priority"] == "P1"
      wo1_id = bd1_data["wo_id"]

      # T-02: Dispatch picks skilled technician in same zone (TECH-1)
      assign1 = client.post(
          f"/api/v1/work-orders/{wo1_id}/assign", json={"shift": "A"}
      )
      assert assign1.status_code == 200
      assert assign1.get_json()["technician_id"] == t_skilled_z1["tech_id"]

      # T-03: Start mechanical asset without lock_out_confirmed -> 422
      assert (
          client.post(
              f"/api/v1/work-orders/{wo1_id}/start",
              json={"lock_out_confirmed": False},
          ).status_code
          == 422
      )

      # Start with lock-out confirmed + lock_number -> 200
      assert (
          client.post(
              f"/api/v1/work-orders/{wo1_id}/start",
              json={"lock_out_confirmed": True, "lock_number": "LOTO-101"},
          ).status_code
          == 200
      )

      # T-08 & 422 boundary: qty < 1 rejected, valid parts recorded
      assert (
          client.post(
              f"/api/v1/work-orders/{wo1_id}/parts",
              json={"part_no": "P-100", "qty": 0, "unit_cost": 12.5},
          ).status_code
          == 422
      )
      assert (
          client.post(
              f"/api/v1/work-orders/{wo1_id}/parts",
              json={"part_no": "P-100", "qty": 2, "unit_cost": 15.0},
          ).status_code
          == 201
      )

      # T-04: Closing before completed -> 422
      assert (
          client.post(
              f"/api/v1/work-orders/{wo1_id}/close",
              json={
                  "cause_code": "BEARING_WEAR",
                  "downtime_min": 30,
                  "root_cause_text": "Fatigue",
              },
          ).status_code
          == 422
      )

      # Complete and close WO1 (downtime 30 min, P1 requires root_cause_text)
      assert (
          client.post(
              f"/api/v1/work-orders/{wo1_id}/complete",
              json={"action_taken": "Replaced bearing"},
          ).status_code
          == 200
      )
      assert (
          client.post(
              f"/api/v1/work-orders/{wo1_id}/close",
              json={
                  "cause_code": "BEARING_WEAR",
                  "action_taken": "Replaced bearing",
                  "downtime_min": 30,
                  "root_cause_text": "Lubrication starvation",
                  "closed_by": "SUP-1",
              },
          ).status_code
          == 200
      )

      # T-05 & T-06: Two additional closed orders (90 min and 60 min) -> MTTR = 60, repeat listed
      for idx, (dt, days_ago) in enumerate([(90, 20), (60, 5)], start=2):
        ts = datetime.now(timezone.utc) - timedelta(days=days_ago)
        req = BreakdownRequest(
            request_id=f"REQ-{idx}",
            asset_id="AST-MECH-1",
            reported_by="OP-1",
            symptom="Repeat bearing noise",
            safety_impact="none",
            production_impact="none",
            priority="P3",
            created_at=ts,
        )
        db.session.add(req)
        db.session.flush()

        wo = WorkOrder(
            wo_id=f"WO-{idx}",
            request_id=req.request_id,
            asset_id="AST-MECH-1",
            status="closed",
            skill_required="mechanical",
            technician_id=t_other_zone["tech_id"],
            due_by=ts + timedelta(hours=8),
            created_at=ts,
            closed_at=ts,
        )
        db.session.add(wo)
        db.session.flush()

        rr = RepairRecord(
            wo_id=wo.wo_id,
            cause_code="BEARING_WEAR",
            action_taken="Re-greased",
            downtime_min=dt,
            root_cause_text=None,
            closed_by="SUP-1",
        )
        db.session.add(rr)
      db.session.commit()

      mttr_res = client.get("/api/v1/reports/mttr?asset_class=mechanical")
      assert mttr_res.status_code == 200
      assert mttr_res.get_json() == {"mttr_min": 60.0, "count": 3}

      repeats_res = client.get("/api/v1/reports/repeats?days=30")
      assert repeats_res.status_code == 200
      repeats_data = repeats_res.get_json()
      assert len(repeats_data) == 1
      assert repeats_data[0]["asset_id"] == "AST-MECH-1"
      assert repeats_data[0]["cause_code"] == "BEARING_WEAR"
      assert len(repeats_data[0]["wo_ids"]) == 3
    finally:
      db.session.rollback()
      db.session.remove()
      db.drop_all()