from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
from typing import Optional
from .extensions import db
from .models import (
    Asset,
    BreakdownRequest,
    PartIssue,
    RepairRecord,
    Technician,
    WorkOrder,
)

VALID_SAFETY_IMPACTS = {"none", "minor", "major"}
VALID_PRODUCTION_IMPACTS = {"none", "partial", "line_down"}
VALID_CRITICALITIES = {"A", "B", "C"}
VALID_SHIFTS = {"A", "B", "C"}
ENERGY_ISOLATION_TYPES = {"electrical", "mechanical", "hydraulic"}


class ServiceError(Exception):

  def __init__(self, message: str, status_code: int = 422):
    super().__init__(message)
    self.message = message
    self.status_code = status_code


def compute_priority(
    safety_impact: str, production_impact: str, criticality: str
) -> str:
  if safety_impact == "major" or production_impact == "line_down":
    return "P1"
  if (
      safety_impact == "minor"
      or production_impact == "partial"
      or criticality == "A"
  ):
    return "P2"
  if production_impact == "none":
    return "P3"
  return "P4"


def compute_due_by(created_at: datetime, priority: str) -> datetime:
  if priority == "P1":
    return created_at + timedelta(minutes=30)
  if priority == "P2":
    return created_at + timedelta(hours=2)
  if priority == "P3":
    return created_at + timedelta(hours=8)
  return created_at + timedelta(days=3)


def create_asset_service(payload: dict) -> Asset:
  if not isinstance(payload, dict):
    raise ServiceError("JSON body is required", 400)

  required = ["name", "asset_class", "zone", "criticality"]
  missing = [f for f in required if not payload.get(f)]
  if missing:
    raise ServiceError(f"Missing required fields: {', '.join(missing)}", 400)

  criticality = str(payload["criticality"]).upper()
  if criticality not in VALID_CRITICALITIES:
    raise ServiceError("Invalid criticality (must be A, B, or C)", 422)

  energy_types = payload.get("energy_types") or []
  cause_codes = payload.get("cause_codes") or []
  if not isinstance(energy_types, list) or not isinstance(cause_codes, list):
    raise ServiceError("energy_types and cause_codes must be lists", 422)

  asset = Asset(
      asset_id=str(payload["asset_id"]) if payload.get("asset_id") else None,
      name=str(payload["name"]).strip(),
      asset_class=str(payload["asset_class"]).strip(),
      zone=str(payload["zone"]).strip(),
      criticality=criticality,
      energy_types=[str(e).lower() for e in energy_types],
      cause_codes=[str(c) for c in cause_codes],
  )
  if asset.asset_id and db.session.get(Asset, asset.asset_id):
    raise ServiceError("Asset with this asset_id already exists", 409)

  db.session.add(asset)
  db.session.commit()
  return asset


def create_technician_service(payload: dict) -> Technician:
  if not isinstance(payload, dict):
    raise ServiceError("JSON body is required", 400)

  required = ["skills", "zone", "shift"]
  missing = [f for f in required if payload.get(f) is None]
  if missing:
    raise ServiceError(f"Missing required fields: {', '.join(missing)}", 400)

  if not isinstance(payload["skills"], list) or not payload["skills"]:
    raise ServiceError("skills must be a non-empty list", 422)

  shift = str(payload["shift"]).upper()
  if shift not in VALID_SHIFTS:
    raise ServiceError("Invalid shift (must be A, B, or C)", 422)

  tech = Technician(
      tech_id=str(payload["tech_id"]) if payload.get("tech_id") else None,
      skills=[str(s) for s in payload["skills"]],
      zone=str(payload["zone"]).strip(),
      shift=shift,
      on_call=bool(payload.get("on_call", False)),
  )
  if tech.tech_id and db.session.get(Technician, tech.tech_id):
    raise ServiceError("Technician with this tech_id already exists", 409)

  db.session.add(tech)
  db.session.commit()
  return tech


def create_breakdown_service(payload: dict) -> tuple[BreakdownRequest, WorkOrder]:
  if not isinstance(payload, dict):
    raise ServiceError("JSON body is required", 400)

  required = [
      "asset_id",
      "reported_by",
      "symptom",
      "safety_impact",
      "production_impact",
  ]
  missing = [f for f in required if payload.get(f) is None]
  if missing:
    raise ServiceError(f"Missing required fields: {', '.join(missing)}", 400)

  symptom = str(payload["symptom"])
  if len(symptom) > 500:
    raise ServiceError("symptom exceeds 500 characters", 422)

  safety_impact = str(payload["safety_impact"])
  production_impact = str(payload["production_impact"])
  if (
      safety_impact not in VALID_SAFETY_IMPACTS
      or production_impact not in VALID_PRODUCTION_IMPACTS
  ):
    raise ServiceError("Invalid safety_impact or production_impact value", 422)

  asset = db.session.get(Asset, str(payload["asset_id"]))
  if not asset:
    raise ServiceError("Asset not found", 404)

  now = datetime.now(timezone.utc)
  priority = compute_priority(safety_impact, production_impact, asset.criticality)
  due_by = compute_due_by(now, priority)

  req = BreakdownRequest(
      request_id=(
          str(payload["request_id"]) if payload.get("request_id") else None
      ),
      asset_id=asset.asset_id,
      reported_by=str(payload["reported_by"]).strip(),
      symptom=symptom.strip(),
      safety_impact=safety_impact,
      production_impact=production_impact,
      priority=priority,
      created_at=now,
  )
  db.session.add(req)
  db.session.flush()

  skill_required = str(
      payload.get("skill_required") or asset.asset_class
  ).strip()
  wo = WorkOrder(
      request_id=req.request_id,
      asset_id=asset.asset_id,
      status="new",
      skill_required=skill_required,
      due_by=due_by,
      created_at=now,
  )
  db.session.add(wo)
  db.session.commit()
  return req, wo


def _open_wo_count(tech_id: str) -> int:
  return (
      WorkOrder.query.filter(
          WorkOrder.technician_id == tech_id,
          WorkOrder.status.in_(["assigned", "in_progress", "waiting_parts"]),
      ).count()
  )


def assign_technician_service(
    wo_id: str, payload: Optional[dict]
) -> WorkOrder:
  wo = db.session.get(WorkOrder, wo_id)
  if not wo:
    raise ServiceError("Work order not found", 404)
  if wo.status in {"completed", "closed"}:
    raise ServiceError(f"Cannot assign from status '{wo.status}'", 422)

  asset = db.session.get(Asset, wo.asset_id)
  req = db.session.get(BreakdownRequest, wo.request_id)
  payload = payload or {}

  if payload.get("tech_id"):
    tech = db.session.get(Technician, str(payload["tech_id"]))
    if not tech:
      raise ServiceError("Technician not found", 404)
    if wo.skill_required not in (tech.skills or []):
      raise ServiceError("Technician lacks required skill", 409)
    chosen = tech
  else:
    shift = str(payload.get("shift") or "A").upper()
    absent_ids = {str(x) for x in (payload.get("absent_tech_ids") or [])}

    candidates = [
        t
        for t in Technician.query.all()
        if t.tech_id not in absent_ids
        and wo.skill_required in (t.skills or [])
        and t.shift == shift
    ]
    if not candidates and req and req.priority == "P1":
      candidates = [
          t
          for t in Technician.query.all()
          if t.tech_id not in absent_ids
          and wo.skill_required in (t.skills or [])
          and t.on_call
      ]
    if not candidates:
      raise ServiceError("No qualified technician available", 409)

    candidates.sort(
        key=lambda t: (
            0 if asset and t.zone == asset.zone else 1,
            _open_wo_count(t.tech_id),
            t.tech_id,
        )
    )
    chosen = candidates[0]

  wo.technician_id = chosen.tech_id
  wo.status = "assigned"
  db.session.commit()
  return wo


def start_work_order_service(
    wo_id: str, payload: Optional[dict]
) -> WorkOrder:
  wo = db.session.get(WorkOrder, wo_id)
  if not wo:
    raise ServiceError("Work order not found", 404)
  if wo.status not in {"assigned", "waiting_parts"}:
    raise ServiceError(f"Cannot start work order from status '{wo.status}'", 422)

  asset = db.session.get(Asset, wo.asset_id)
  payload = payload or {}
  requires_loto = bool(
      asset and (set(asset.energy_types or []) & ENERGY_ISOLATION_TYPES)
  )
  loto_confirmed = bool(payload.get("lock_out_confirmed", False))
  lock_number = payload.get("lock_number")

  if requires_loto and not loto_confirmed:
    raise ServiceError(
        "lock_out_confirmed is required for energy-isolated assets", 422
    )
  if requires_loto and not lock_number:
    raise ServiceError(
        "lock_number is required when confirming lock-out", 422
    )

  wo.lock_out_confirmed = loto_confirmed
  wo.lock_number = str(lock_number).strip() if lock_number else None
  wo.status = "in_progress"
  if wo.started_at is None:
    wo.started_at = datetime.now(timezone.utc)
  db.session.commit()
  return wo


def issue_part_service(wo_id: str, payload: dict) -> PartIssue:
  wo = db.session.get(WorkOrder, wo_id)
  if not wo:
    raise ServiceError("Work order not found", 404)
  if wo.status == "closed":
    raise ServiceError("Cannot issue parts on a closed work order", 422)
  if not isinstance(payload, dict):
    raise ServiceError("JSON body is required", 400)

  part_no = payload.get("part_no")
  qty = payload.get("qty")
  if not part_no or qty is None:
    raise ServiceError("part_no and qty are required", 400)

  if isinstance(qty, bool) or not isinstance(qty, int) or qty < 1:
    raise ServiceError("qty must be an integer >= 1", 422)

  try:
    unit_cost = Decimal(str(payload.get("unit_cost", "0.00")))
  except InvalidOperation:
    raise ServiceError("unit_cost must be a valid decimal", 422)

  part = PartIssue(
      wo_id=wo.wo_id,
      part_no=str(part_no).strip(),
      qty=qty,
      unit_cost=unit_cost,
  )
  if payload.get("wait_for_parts") and wo.status == "in_progress":
    wo.status = "waiting_parts"

  db.session.add(part)
  db.session.commit()
  return part


def complete_work_order_service(
    wo_id: str, payload: Optional[dict]
) -> WorkOrder:
  wo = db.session.get(WorkOrder, wo_id)
  if not wo:
    raise ServiceError("Work order not found", 404)
  if wo.status != "in_progress":
    raise ServiceError(
        f"Work order must be in_progress to complete (current: {wo.status})",
        409,
    )

  payload = payload or {}
  action_taken = str(payload.get("action_taken") or "").strip()
  if not action_taken:
    raise ServiceError("action_taken is required", 400)

  wo.status = "completed"
  wo.completed_at = datetime.now(timezone.utc)
  db.session.commit()
  return wo


def close_work_order_service(
    wo_id: str, payload: Optional[dict]
) -> WorkOrder:
  wo = db.session.get(WorkOrder, wo_id)
  if not wo:
    raise ServiceError("Work order not found", 404)
  if wo.status != "completed":
    raise ServiceError(
        "Work order must be completed before closing", 422
    )

  asset = db.session.get(Asset, wo.asset_id)
  req = db.session.get(BreakdownRequest, wo.request_id)
  payload = payload or {}

  cause_code = str(payload.get("cause_code") or "").strip()
  action_taken = str(payload.get("action_taken") or "").strip()
  closed_by = str(payload.get("closed_by") or "system").strip()
  root_cause_text = payload.get("root_cause_text")
  downtime_min = payload.get("downtime_min")

  if not cause_code or downtime_min is None:
    raise ServiceError("cause_code and downtime_min are required", 400)

  if isinstance(downtime_min, bool) or not isinstance(downtime_min, int):
    raise ServiceError("downtime_min must be an integer", 422)
  if downtime_min < 0:
    raise ServiceError("downtime_min must be 0 or greater", 422)

  allowed_causes = asset.cause_codes if asset else []
  if allowed_causes and cause_code not in allowed_causes:
    raise ServiceError("cause_code is not in asset cause_codes list", 422)

  if req and req.priority in {"P1", "P2"}:
    if not root_cause_text or not str(root_cause_text).strip():
      raise ServiceError(
          "root_cause_text is required for P1 and P2 work orders", 422
      )

  record = RepairRecord(
      wo_id=wo.wo_id,
      cause_code=cause_code,
      action_taken=action_taken or "Completed repair",
      downtime_min=downtime_min,
      root_cause_text=(
          str(root_cause_text).strip() if root_cause_text else None
      ),
      closed_by=closed_by,
  )
  db.session.add(record)

  now = datetime.now(timezone.utc)
  wo.status = "closed"
  wo.closed_at = now
  db.session.commit()
  return wo