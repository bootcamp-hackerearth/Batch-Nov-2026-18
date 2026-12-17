from datetime import datetime, timedelta, timezone
from flask import Blueprint, jsonify, request
from .extensions import db
from .models import Asset, BreakdownRequest, RepairRecord, Technician, WorkOrder
from .services import (
    ServiceError,
    assign_technician_service,
    close_work_order_service,
    complete_work_order_service,
    create_asset_service,
    create_breakdown_service,
    create_technician_service,
    issue_part_service,
    start_work_order_service,
)

api_bp = Blueprint("api", __name__, url_prefix="/api/v1")


def _iso(dt):
  if dt is None:
    return None
  if dt.tzinfo is None:
    dt = dt.replace(tzinfo=timezone.utc)
  return dt.isoformat()


def _serialize_wo(wo: WorkOrder) -> dict:
  return {
      "wo_id": wo.wo_id,
      "request_id": wo.request_id,
      "asset_id": wo.asset_id,
      "status": wo.status,
      "skill_required": wo.skill_required,
      "technician_id": wo.technician_id,
      "lock_out_confirmed": wo.lock_out_confirmed,
      "lock_number": wo.lock_number,
      "due_by": _iso(wo.due_by),
      "started_at": _iso(wo.started_at),
      "completed_at": _iso(wo.completed_at),
      "closed_at": _iso(wo.closed_at),
      "created_at": _iso(wo.created_at),
  }


@api_bp.get("/health")
def health():
  return jsonify({"status": "ok"}), 200


@api_bp.post("/assets")
def create_asset():
  asset = create_asset_service(request.get_json(silent=True) or {})
  return (
      jsonify({
          "asset_id": asset.asset_id,
          "name": asset.name,
          "asset_class": asset.asset_class,
          "zone": asset.zone,
          "criticality": asset.criticality,
          "energy_types": asset.energy_types,
          "cause_codes": asset.cause_codes,
      }),
      201,
  )


@api_bp.post("/technicians")
def create_technician():
  tech = create_technician_service(request.get_json(silent=True) or {})
  return (
      jsonify({
          "tech_id": tech.tech_id,
          "skills": tech.skills,
          "zone": tech.zone,
          "shift": tech.shift,
          "on_call": tech.on_call,
      }),
      201,
  )


@api_bp.post("/breakdowns")
def create_breakdown():
  req, wo = create_breakdown_service(request.get_json(silent=True) or {})
  return (
      jsonify({
          "request_id": req.request_id,
          "wo_id": wo.wo_id,
          "priority": req.priority,
          "due_by": _iso(wo.due_by),
      }),
      201,
  )


@api_bp.get("/work-orders")
def list_work_orders():
  status_filter = request.args.get("status")
  priority_filter = request.args.get("priority")

  query = WorkOrder.query
  if status_filter:
    query = query.filter(WorkOrder.status == status_filter)

  orders = query.all()
  if priority_filter:
    req_map = {
        r.request_id: r.priority for r in BreakdownRequest.query.all()
    }
    orders = [
        o for o in orders if req_map.get(o.request_id) == priority_filter
    ]

  return jsonify([_serialize_wo(o) for o in orders]), 200


@api_bp.post("/work-orders/<wo_id>/assign")
def assign_technician(wo_id: str):
  wo = assign_technician_service(wo_id, request.get_json(silent=True) or {})
  return jsonify({"wo_id": wo.wo_id, "technician_id": wo.technician_id, "status": wo.status}), 200


@api_bp.post("/work-orders/<wo_id>/start")
def start_work_order(wo_id: str):
  wo = start_work_order_service(wo_id, request.get_json(silent=True) or {})
  return jsonify({"wo_id": wo.wo_id, "status": wo.status}), 200


@api_bp.post("/work-orders/<wo_id>/parts")
def issue_part(wo_id: str):
  part = issue_part_service(wo_id, request.get_json(silent=True) or {})
  return (
      jsonify({
          "part_issue_id": part.id,
          "wo_id": part.wo_id,
          "part_no": part.part_no,
          "qty": part.qty,
          "unit_cost": str(part.unit_cost),
      }),
      201,
  )


@api_bp.post("/work-orders/<wo_id>/complete")
def complete_work_order(wo_id: str):
  wo = complete_work_order_service(wo_id, request.get_json(silent=True) or {})
  return jsonify({"wo_id": wo.wo_id, "status": wo.status}), 200


@api_bp.post("/work-orders/<wo_id>/close")
def close_work_order(wo_id: str):
  wo = close_work_order_service(wo_id, request.get_json(silent=True) or {})
  return jsonify({"wo_id": wo.wo_id, "status": wo.status, "closed_at": _iso(wo.closed_at)}), 200


@api_bp.get("/reports/mttr")
def report_mttr():
  asset_class = request.args.get("asset_class")
  closed_orders = WorkOrder.query.filter(WorkOrder.status == "closed").all()
  asset_map = {a.asset_id: a for a in Asset.query.all()}
  repair_map = {r.wo_id: r for r in RepairRecord.query.all()}

  downtimes = []
  for wo in closed_orders:
    rr = repair_map.get(wo.wo_id)
    if rr is None:
      continue
    if asset_class:
      asset = asset_map.get(wo.asset_id)
      if not asset or asset.asset_class != asset_class:
        continue
    downtimes.append(rr.downtime_min)

  count = len(downtimes)
  mttr_min = (sum(downtimes) / count) if count else 0.0
  return jsonify({"mttr_min": mttr_min, "count": count}), 200


@api_bp.get("/reports/repeats")
def report_repeats():
  days_raw = request.args.get("days", "30")
  try:
    days = int(days_raw)
  except ValueError:
    raise ServiceError("days must be an integer", 422)
  if days < 1:
    raise ServiceError("days must be >= 1", 422)

  cutoff = datetime.now(timezone.utc) - timedelta(days=days)
  closed_orders = WorkOrder.query.filter(WorkOrder.status == "closed").all()
  repair_map = {r.wo_id: r for r in RepairRecord.query.all()}
  req_map = {r.request_id: r for r in BreakdownRequest.query.all()}

  grouped: dict[tuple[str, str], list[tuple[datetime, str]]] = {}
  for wo in closed_orders:
    rr = repair_map.get(wo.wo_id)
    req = req_map.get(wo.request_id)
    if not rr or not req:
      continue
    ts = req.created_at
    if ts.tzinfo is None:
      ts = ts.replace(tzinfo=timezone.utc)
    if ts >= cutoff:
      grouped.setdefault((wo.asset_id, rr.cause_code), []).append((ts, wo.wo_id))

  repeats = []
  for (asset_id, cause_code), entries in grouped.items():
    if len(entries) >= 2:
      entries.sort(key=lambda item: item[0])
      repeats.append({
          "asset_id": asset_id,
          "cause_code": cause_code,
          "wo_ids": [wo_id for _, wo_id in entries],
      })

  return jsonify(repeats), 200