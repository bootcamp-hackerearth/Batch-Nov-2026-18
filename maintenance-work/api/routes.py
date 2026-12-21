from datetime import datetime, timezone
from decimal import Decimal
import uuid

from flask import Blueprint, jsonify, request
from sqlalchemy.exc import IntegrityError

from intake.priority import calculate_due_by, calculate_priority
from intake.request import validate_breakdown_payload
from reports.mttr import calculate_mttr
from reports.repeats import find_repeat_failures
from sla.monitor import is_sla_breached
from workorders.dispatch import select_technician
from workorders.lifecycle import can_transition
from workorders.lockout import requires_lockout
from workorders.parts import parse_part_issue
from workorders.repair import validate_close_payload

from .database import db
from .errors import ServiceError
from .models import (
    Asset,
    BreakdownRequest,
    PartIssue,
    RepairRecord,
    Technician,
    WorkOrder,
)

api_bp = Blueprint("api", __name__, url_prefix="/api/v1")


def _utc_now() -> datetime:
  return datetime.now(timezone.utc)


def _json_error(message: str, status_code: int):
  return jsonify({"error": message}), status_code


def _infer_skill(asset: Asset) -> str:
  if asset.asset_class in {"hydraulic", "mechanical", "electrical"}:
    return asset.asset_class
  energy = set(asset.energy_types or [])
  for skill in ("hydraulic", "mechanical", "electrical"):
    if skill in energy:
      return skill
  return "mechanical"


@api_bp.errorhandler(ServiceError)
def handle_service_error(err: ServiceError):
  return _json_error(err.message, err.status_code)


@api_bp.get("/health")
def health():
  return jsonify({"status": "ok"}), 200


@api_bp.post("/breakdowns")
def create_breakdown():
  payload = request.get_json(silent=True)
  if not isinstance(payload, dict):
    return _json_error("Invalid JSON payload", 400)

  asset_id = payload.get("asset_id")
  reported_by = payload.get("reported_by")
  if not asset_id or not reported_by:
    return _json_error("asset_id and reported_by are required", 400)

  asset = db.session.get(Asset, asset_id)
  if asset is None:
    return _json_error(f"Asset {asset_id} not found", 404)

  try:
    symptom, safety_impact, production_impact = validate_breakdown_payload(
        payload
    )
  except ValueError as exc:
    return _json_error(str(exc), 422)

  created_at = _utc_now()
  priority = calculate_priority(
      safety_impact, production_impact, asset.criticality or "C"
  )
  due_by = calculate_due_by(priority, created_at)

  suffix = uuid.uuid4().hex[:8].upper()
  request_id = f"REQ-{suffix}"
  wo_id = f"WO-{suffix}"

  req = BreakdownRequest(
      request_id=request_id,
      asset_id=asset.asset_id,
      reported_by=str(reported_by),
      symptom=symptom,
      safety_impact=safety_impact,
      production_impact=production_impact,
      priority=priority,
      created_at=created_at,
  )
  wo = WorkOrder(
      wo_id=wo_id,
      request_id=request_id,
      asset_id=asset.asset_id,
      status="new",
      skill_required=_infer_skill(asset),
      due_by=due_by,
      created_at=created_at,
  )

  db.session.add(req)
  db.session.add(wo)
  try:
    db.session.commit()
  except IntegrityError:
    db.session.rollback()
    return _json_error("Failed to persist breakdown work order", 409)

  return (
      jsonify({
          "request_id": request_id,
          "wo_id": wo_id,
          "asset_id": asset.asset_id,
          "status": wo.status,
          "priority": priority,
          "due_by": due_by.isoformat(),
      }),
      201,
  )


@api_bp.get("/work-orders")
def list_work_orders():
  status_filter = request.args.get("status")
  query = WorkOrder.query
  if status_filter:
    query = query.filter_by(status=status_filter)

  rows = query.order_by(WorkOrder.created_at.desc()).all()
  now = _utc_now()
  return (
      jsonify([
          {
              "wo_id": wo.wo_id,
              "request_id": wo.request_id,
              "asset_id": wo.asset_id,
              "status": wo.status,
              "skill_required": wo.skill_required,
              "technician_id": wo.technician_id,
              "lock_out_confirmed": wo.lock_out_confirmed,
              "lock_number": wo.lock_number,
              "due_by": wo.due_by.isoformat() if wo.due_by else None,
              "sla_breached": is_sla_breached(wo.status, wo.due_by, now=now),
          }
          for wo in rows
      ]),
      200,
  )


@api_bp.post("/work-orders/<wo_id>/assign")
def assign_technician(wo_id: str):
  wo = db.session.get(WorkOrder, wo_id)
  if wo is None:
    return _json_error(f"Work order {wo_id} not found", 404)

  payload = request.get_json(silent=True) or {}
  shift = str(payload.get("shift") or "A")
  absent_ids = set(payload.get("absent_tech_ids") or [])

  asset = db.session.get(Asset, wo.asset_id)
  req = db.session.get(BreakdownRequest, wo.request_id)
  is_p1 = bool(req and req.priority == "P1")

  techs = Technician.query.all()
  open_rows = (
      db.session.query(WorkOrder.technician_id, db.func.count(WorkOrder.wo_id))
      .filter(
          WorkOrder.technician_id.isnot(None),
          WorkOrder.status.in_(["assigned", "in_progress", "waiting_parts"]),
      )
      .group_by(WorkOrder.technician_id)
      .all()
  )
  open_counts = {tech_id: count for tech_id, count in open_rows}

  chosen = select_technician(
      technicians=techs,
      skill_required=wo.skill_required,
      shift=shift,
      asset_zone=asset.zone if asset else None,
      open_counts=open_counts,
      absent_ids=absent_ids,
      is_p1=is_p1,
  )
  if chosen is None:
    return _json_error("No qualified technician available", 409)

  if wo.status != "assigned" and not can_transition(wo.status, "assigned"):
    return _json_error(f"Cannot assign from status {wo.status}", 409)

  wo.technician_id = chosen.tech_id
  wo.status = "assigned"
  db.session.commit()

  return (
      jsonify({
          "wo_id": wo.wo_id,
          "status": wo.status,
          "technician_id": wo.technician_id,
      }),
      200,
  )


@api_bp.post("/work-orders/<wo_id>/start")
def start_work_order(wo_id: str):
  wo = db.session.get(WorkOrder, wo_id)
  if wo is None:
    return _json_error(f"Work order {wo_id} not found", 404)

  if not can_transition(wo.status, "in_progress"):
    return _json_error(f"Cannot start from status {wo.status}", 409)

  payload = request.get_json(silent=True) or {}
  asset = db.session.get(Asset, wo.asset_id)
  needs_loto = requires_lockout(asset.energy_types if asset else [])

  lock_confirmed = bool(payload.get("lock_out_confirmed", False))
  lock_number = payload.get("lock_number")

  if needs_loto and not lock_confirmed:
    return _json_error("LOTO confirmation required for energized asset", 422)
  if needs_loto and (not lock_number or not str(lock_number).strip()):
    return _json_error("lock_number is required when LOTO is confirmed", 422)

  wo.lock_out_confirmed = lock_confirmed
  wo.lock_number = str(lock_number).strip() if lock_number else None
  wo.started_at = _utc_now()
  wo.status = "in_progress"
  db.session.commit()

  return jsonify({"wo_id": wo.wo_id, "status": wo.status}), 200


@api_bp.post("/work-orders/<wo_id>/parts")
def issue_part(wo_id: str):
  wo = db.session.get(WorkOrder, wo_id)
  if wo is None:
    return _json_error(f"Work order {wo_id} not found", 404)

  payload = request.get_json(silent=True)
  if not isinstance(payload, dict):
    return _json_error("Invalid JSON payload", 400)

  part_no = payload.get("part_no")
  if not part_no:
    return _json_error("part_no is required", 400)

  try:
    qty, unit_cost = parse_part_issue(
        payload.get("qty"), payload.get("unit_cost", Decimal("0.00"))
    )
  except ValueError as exc:
    return _json_error(str(exc), 422)

  part = PartIssue(
      wo_id=wo.wo_id,
      part_no=str(part_no),
      qty=qty,
      unit_cost=unit_cost,
  )
  db.session.add(part)
  db.session.commit()

  return (
      jsonify({
          "wo_id": wo.wo_id,
          "part_no": part.part_no,
          "qty": part.qty,
          "unit_cost": str(part.unit_cost),
      }),
      201,
  )


@api_bp.post("/work-orders/<wo_id>/complete")
def complete_work_order(wo_id: str):
  wo = db.session.get(WorkOrder, wo_id)
  if wo is None:
    return _json_error(f"Work order {wo_id} not found", 404)

  if not can_transition(wo.status, "completed"):
    return _json_error(f"Cannot complete from status {wo.status}", 409)

  payload = request.get_json(silent=True) or {}
  action_taken = str(payload.get("action_taken") or "").strip()
  if not action_taken:
    return _json_error("action_taken is required", 422)

  wo.completed_at = _utc_now()
  wo.status = "completed"
  db.session.commit()

  return (
      jsonify({
          "wo_id": wo.wo_id,
          "status": wo.status,
          "action_taken": action_taken,
      }),
      200,
  )


@api_bp.post("/work-orders/<wo_id>/close")
def close_work_order(wo_id: str):
  wo = db.session.get(WorkOrder, wo_id)
  if wo is None:
    return _json_error(f"Work order {wo_id} not found", 404)

  if not can_transition(wo.status, "closed"):
    return _json_error(
        "Work order must be completed before closing", 422
    )

  payload = request.get_json(silent=True) or {}
  cause_code = str(payload.get("cause_code") or "").strip()
  closed_by = str(payload.get("closed_by") or "").strip()
  root_cause_text = payload.get("root_cause_text")
  action_taken = str(payload.get("action_taken") or "Completed").strip()

  if not cause_code or not closed_by:
    return _json_error("cause_code and closed_by are required", 400)

  asset = db.session.get(Asset, wo.asset_id)
  req = db.session.get(BreakdownRequest, wo.request_id)

  try:
    downtime_min = validate_close_payload(
        cause_code=cause_code,
        downtime_min=payload.get("downtime_min"),
        allowed_causes=asset.cause_codes if asset else None,
        priority=req.priority if req else None,
        root_cause_text=root_cause_text,
    )
  except ValueError as exc:
    return _json_error(str(exc), 422)

  record = RepairRecord(
      wo_id=wo.wo_id,
      cause_code=cause_code,
      action_taken=action_taken,
      downtime_min=downtime_min,
      root_cause_text=root_cause_text,
      closed_by=closed_by,
  )
  db.session.add(record)
  wo.closed_at = _utc_now()
  wo.status = "closed"
  db.session.commit()

  return jsonify({"wo_id": wo.wo_id, "status": wo.status}), 200


@api_bp.get("/reports/mttr")
def report_mttr():
  asset_class = request.args.get("asset_class")
  query = (
      db.session.query(RepairRecord.downtime_min)
      .join(WorkOrder, RepairRecord.wo_id == WorkOrder.wo_id)
      .join(Asset, WorkOrder.asset_id == Asset.asset_id)
      .filter(WorkOrder.status == "closed")
  )
  if asset_class:
    query = query.filter(Asset.asset_class == asset_class)

  downtimes = [row[0] for row in query.all()]
  mttr_min, count = calculate_mttr(downtimes)
  return jsonify({"mttr_min": mttr_min, "count": count}), 200


@api_bp.get("/reports/repeats")
def report_repeats():
  days_raw = request.args.get("days", "30")
  try:
    days = int(days_raw)
  except ValueError:
    return _json_error("days must be an integer", 422)
  if days < 1:
    return _json_error("days must be >= 1", 422)

  rows = (
      db.session.query(
          WorkOrder.asset_id,
          RepairRecord.cause_code,
          WorkOrder.wo_id,
          WorkOrder.closed_at,
      )
      .join(RepairRecord, RepairRecord.wo_id == WorkOrder.wo_id)
      .filter(WorkOrder.status == "closed", WorkOrder.closed_at.isnot(None))
      .all()
  )
  records = [
      (asset_id, cause_code, wo_id, closed_at)
      for asset_id, cause_code, wo_id, closed_at in rows
  ]
  return jsonify(find_repeat_failures(records, window_days=days)), 200