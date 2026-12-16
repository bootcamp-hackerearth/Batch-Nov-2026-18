from datetime import datetime, timedelta
from types import SimpleNamespace

from flask import Blueprint, request, jsonify
from sqlalchemy import select, func

from api.database import SessionLocal
from api.models import (
    Asset, BreakdownRequest, WorkOrder,
    Technician, PartIssue, RepairRecord, SpareStock
)
from intake.priority import calculate_priority, calculate_due_by
from workorders.dispatch import dispatch_technician
from sla.monitor import check_sla


api = Blueprint("api", __name__, url_prefix="/api/v1")


@api.route("/breakdowns", methods=["POST"])
def create_breakdown():
    data = request.get_json(silent=True) or {}

    required = [
        "asset_id", "reported_by", "symptom",
        "safety_impact", "production_impact"
    ]

    if any(not data.get(field) for field in required):
        return jsonify({"error": "Missing required fields"}), 400

    if len(data["symptom"]) > 500:
        return jsonify({"error": "Symptom cannot exceed 500 characters"}), 422

    if data["safety_impact"] not in ["none", "minor", "major"]:
        return jsonify({"error": "Invalid safety impact"}), 422

    if data["production_impact"] not in ["none", "partial", "line_down"]:
        return jsonify({"error": "Invalid production impact"}), 422

    with SessionLocal() as session:
        asset = session.get(Asset, data["asset_id"])

        if not asset:
            return jsonify({"error": "Asset not found"}), 404

        created_at = datetime.now()

        priority = calculate_priority(
            data["safety_impact"],
            data["production_impact"],
            asset.criticality
        )

        due_by = calculate_due_by(priority, created_at)

        breakdown = BreakdownRequest(
            asset_id=asset.asset_id,
            reported_by=data["reported_by"],
            symptom=data["symptom"],
            safety_impact=data["safety_impact"],
            production_impact=data["production_impact"],
            priority=priority,
            created_at=created_at
        )

        session.add(breakdown)
        session.flush()

        work_order = WorkOrder(
            request_id=breakdown.request_id,
            asset_id=asset.asset_id,
            status="new",
            skill_required=data.get("skill_required", "mechanical"),
            technician_id=None,
            lock_out_confirmed=False,
            lock_number=None,
            due_by=due_by
        )

        session.add(work_order)
        session.commit()

        return jsonify({
            "request_id": breakdown.request_id,
            "wo_id": work_order.wo_id,
            "priority": priority,
            "due_by": due_by.isoformat()
        }), 201


@api.route("/work-orders", methods=["GET"])
def list_work_orders():
    with SessionLocal() as session:
        query = select(WorkOrder, BreakdownRequest).join(
            BreakdownRequest,
            WorkOrder.request_id == BreakdownRequest.request_id
        )

        if request.args.get("status"):
            query = query.where(
                WorkOrder.status == request.args["status"]
            )

        if request.args.get("priority"):
            query = query.where(
                BreakdownRequest.priority == request.args["priority"]
            )

        results = session.execute(query).all()

        return jsonify([
            {
                "wo_id": wo.wo_id,
                "request_id": wo.request_id,
                "asset_id": wo.asset_id,
                "status": wo.status,
                "priority": br.priority,
                "due_by": wo.due_by.isoformat()
            }
            for wo, br in results
        ]), 200


@api.route("/work-orders/<wo_id>/assign", methods=["POST"])
def assign_work_order(wo_id):
    with SessionLocal() as session:
        wo = session.get(WorkOrder, wo_id)

        if not wo:
            return jsonify({"error": "Work order not found"}), 404

        if wo.status != "new":
            return jsonify({"error": "Work order must be new to assign"}), 409

        asset = session.get(Asset, wo.asset_id)
        technicians = session.query(Technician).all()

        if not asset:
            return jsonify({"error": "Asset not found"}), 404

        open_orders = {
            tech.tech_id: session.query(WorkOrder).filter(
                WorkOrder.technician_id == tech.tech_id,
                WorkOrder.status != "closed"
            ).count()
            for tech in technicians
        }

        technician_list = [
            SimpleNamespace(
                tech_id=t.tech_id,
                skills=t.skills,
                zone=t.zone,
                shift=t.shift,
                on_call=t.on_call,
                absent=False
            )
            for t in technicians
        ]

        data = request.get_json(silent=True) or {}
        current_shift = data.get("current_shift", "A")

        breakdown = session.get(BreakdownRequest, wo.request_id)

        selected = dispatch_technician(
            technician_list,
            wo.skill_required,
            current_shift,
            asset.zone,
            breakdown.priority,
            open_orders
        )

        if not selected:
            return jsonify({
                "error": "No qualified technician available"
            }), 409

        wo.technician_id = selected.tech_id
        wo.status = "assigned"

        session.commit()

        return jsonify({
            "wo_id": wo.wo_id,
            "technician_id": selected.tech_id,
            "status": wo.status
        }), 200


@api.route("/work-orders/<wo_id>/start", methods=["POST"])
def start_work_order_api(wo_id):
    data = request.get_json(silent=True) or {}

    with SessionLocal() as session:
        wo = session.get(WorkOrder, wo_id)

        if not wo:
            return jsonify({"error": "Work order not found"}), 404

        if wo.status != "assigned":
            return jsonify({"error": "Work order must be assigned to start"}), 409

        asset = session.get(Asset, wo.asset_id)

        lockout_required = any(
            energy in ["electrical", "mechanical", "hydraulic"]
            for energy in (asset.energy_types or [])
        )

        if lockout_required:
            lock_number = data.get("lock_number")

            if data.get("lock_out_confirmed") is not True or not lock_number:
                return jsonify({
                    "error": "Valid lock-out confirmation and lock number required"
                }), 422

            wo.lock_out_confirmed = True
            wo.lock_number = lock_number

        wo.status = "in_progress"
        wo.started_at = datetime.now()

        session.commit()

        return jsonify({"status": wo.status}), 200


@api.route("/work-orders/<wo_id>/parts", methods=["POST"])
def issue_part(wo_id):
    data = request.get_json(silent=True) or {}

    if not data.get("part_no") or data.get("qty") is None or data.get("unit_cost") is None:
        return jsonify({"error": "Missing required fields"}), 400

    if not isinstance(data["qty"], int) or isinstance(data["qty"], bool) or data["qty"] < 1:
        return jsonify({"error": "Quantity must be at least 1"}), 422

    with SessionLocal() as session:
        wo = session.get(WorkOrder, wo_id)

        if not wo:
            return jsonify({"error": "Work order not found"}), 404
        
        if wo.status not in ["in_progress", "waiting_parts"]:
            return jsonify({"error": "Work order must be in progress or waiting for parts"}), 409

        stock = session.execute(
            select(SpareStock)
            .where(SpareStock.part_no == data["part_no"])
            .with_for_update()
        ).scalar_one_or_none()

        if not stock:
            return jsonify({"error": "Part not found in stock"}), 422

        if stock.quantity < data["qty"]:
            return jsonify({"error": "Insufficient spare stock"}), 422

        part = PartIssue(
            wo_id=wo_id,
            part_no=data["part_no"],
            qty=data["qty"],
            unit_cost=data["unit_cost"]
        )

        stock.quantity -= data["qty"]
        session.add(part)

        if wo.status == "in_progress":
            wo.status = "waiting_parts"

        session.commit()

        return jsonify({"part_issue_id": part.id}), 201


@api.route("/work-orders/<wo_id>/complete", methods=["POST"])
def complete_work_order(wo_id):
    data = request.get_json(silent=True) or {}

    if not data.get("action_taken"):
        return jsonify({"error": "Action taken is required"}), 400

    with SessionLocal() as session:
        wo = session.get(WorkOrder, wo_id)

        if not wo:
            return jsonify({"error": "Work order not found"}), 404

        if wo.status not in ["in_progress", "waiting_parts"]:
            return jsonify({"error": "Work order must be in progress or waiting for parts"}), 409

        if wo.status == "waiting_parts":
            wo.status = "in_progress"

        wo.action_taken = data["action_taken"]
        wo.status = "completed"
        wo.completed_at = datetime.now()

        session.commit()

        return jsonify({"status": wo.status}), 200


@api.route("/work-orders/<wo_id>/close", methods=["POST"])
def close_work_order(wo_id):
    data = request.get_json(silent=True) or {}

    if not data.get("cause_code") or data.get("downtime_min") is None:
        return jsonify({"error": "Missing required fields"}), 400

    if (
        not isinstance(data["downtime_min"], int)
        or isinstance(data["downtime_min"], bool)
        or data["downtime_min"] < 0
    ):
        return jsonify({"error": "Invalid downtime"}), 422

    with SessionLocal() as session:
        wo = session.get(WorkOrder, wo_id)

        if not wo:
            return jsonify({"error": "Work order not found"}), 404

        if wo.status != "completed":
            return jsonify({"error": "Work order must be completed"}), 409

        if not wo.action_taken:
            return jsonify({"error": "Repair action not recorded"}), 422

        if not wo.technician_id:
            return jsonify({"error": "Assigned technician not found"}), 422

        asset = session.get(Asset, wo.asset_id)
        breakdown = session.get(BreakdownRequest, wo.request_id)

        cause_code = data["cause_code"].strip().casefold()

        valid_codes = {
            code.casefold(): code
            for code in asset.cause_codes
        }

        if cause_code not in valid_codes:
            return jsonify({"error": "Invalid cause code"}), 422

        cause_code = valid_codes[cause_code]

        root_cause = data.get("root_cause_text")

        if breakdown.priority in ["P1", "P2"] and not root_cause:
            return jsonify({"error": "Root cause is required"}), 422

        repair = RepairRecord(
            wo_id=wo_id,
            cause_code=cause_code,
            action_taken=wo.action_taken,
            downtime_min=data["downtime_min"],
            root_cause_text=root_cause,
            closed_by=wo.technician_id,
        )
        session.add(repair)
        wo.status = "closed"
        wo.closed_at = datetime.now()

        session.commit()

        return jsonify({"status": wo.status}), 200
    

@api.route("/reports/mttr", methods=["GET"])
def mttr_report():
    with SessionLocal() as session:
        query = session.query(
            func.avg(RepairRecord.downtime_min),
            func.count(RepairRecord.wo_id)
        ).join(
            WorkOrder,
            RepairRecord.wo_id == WorkOrder.wo_id
        ).filter(
            WorkOrder.status == "closed"
        )

        asset_class = request.args.get("asset_class")
        from_date = request.args.get("from")
        to_date = request.args.get("to")

        if asset_class:
            query = query.join(
                Asset,
                WorkOrder.asset_id == Asset.asset_id
            ).filter(Asset.asset_class == asset_class)

        if from_date:
            query = query.filter(
                WorkOrder.closed_at >= datetime.fromisoformat(from_date)
            )

        if to_date:
            query = query.filter(
                WorkOrder.closed_at <= datetime.fromisoformat(to_date)
            )

        mttr, count = query.one()

        return jsonify({
            "mttr_min": round(float(mttr or 0), 2),
            "count": count
        }), 200
    

@api.route("/reports/repeats", methods=["GET"])
def repeat_failure_report():
    days = request.args.get("days", default=30, type=int)

    if days < 1:
        return jsonify({"error": "Days must be at least 1"}), 422

    cutoff = datetime.now() - timedelta(days=days)

    with SessionLocal() as session:
        results = session.query(
            WorkOrder.asset_id,
            RepairRecord.cause_code,
            WorkOrder.wo_id
        ).join(
            RepairRecord,
            WorkOrder.wo_id == RepairRecord.wo_id
        ).filter(
            WorkOrder.status == "closed",
            WorkOrder.closed_at >= cutoff
        ).all()

        repeats = {}

        for row in results:
            key = (row.asset_id, row.cause_code)
            repeats.setdefault(key, []).append(row.wo_id)

        return jsonify([
            {
                "asset_id": asset_id,
                "cause_code": cause_code,
                "wo_ids": wo_ids
            }
            for (asset_id, cause_code), wo_ids in repeats.items()
            if len(wo_ids) > 1
        ]), 200
    

@api.route("/sla/notifications", methods=["GET"])
def sla_notifications():
    current_time = datetime.now()
    notifications = []

    with SessionLocal() as session:
        results = session.execute(
            select(WorkOrder, BreakdownRequest)
            .join(
                BreakdownRequest,
                WorkOrder.request_id == BreakdownRequest.request_id
            )
            .where(
                WorkOrder.started_at.is_(None),
                WorkOrder.status.in_(["new", "assigned"])
            )
        ).all()

        for wo, breakdown in results:
            message = check_sla(wo, breakdown, current_time)

            if message:
                notifications.append(message)

    return jsonify(notifications), 200