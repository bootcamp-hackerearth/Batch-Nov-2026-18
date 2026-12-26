from datetime import date, datetime, timedelta
import logging
import math
from types import SimpleNamespace

from flask import Blueprint, request, jsonify
from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError

from api.database import SessionLocal
from api.models import (
    Asset, BreakdownRequest, WorkOrder,
    Technician, PartIssue, RepairRecord, SpareStock,
    SupervisorNotification
)
from intake.priority import calculate_priority, calculate_due_by
from workorders.dispatch import dispatch_technician, derive_skill_required
from sla.monitor import check_sla

logger = logging.getLogger(__name__)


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

        skill_required = derive_skill_required(asset.energy_types or [])

        if not skill_required:
            return jsonify({"error": "Unsupported or missing energy types"}), 422

        skill_required_str = ",".join(skill_required)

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
            skill_required=skill_required_str,
            technician_id=None,
            lock_out_confirmed=False,
            lock_number=None,
            due_by=due_by
        )

        session.add(work_order)
        session.commit()

        # Safety-critical breakdowns (safety_impact == "major") trigger
        # an immediate, persisted supervisor notification.
        if data.get("safety_impact") == "major":
            try:
                notification = SupervisorNotification(
                    breakdown_id=breakdown.request_id,
                    work_order_id=work_order.wo_id,
                    notification_type="safety_critical_breakdown",
                    message=(
                        f"Immediate supervisor notification: safety-critical "
                        f"breakdown {breakdown.request_id} "
                        f"(work order {work_order.wo_id}, priority {priority})"
                    ),
                    is_read=False
                )
                session.add(notification)
                session.commit()
            except IntegrityError:
                session.rollback()
                logger.warning(
                    "Duplicate supervisor notification skipped for breakdown %s",
                    breakdown.request_id,
                )
            except Exception:
                session.rollback()
                logger.exception(
                    "Failed to persist supervisor notification for breakdown %s",
                    breakdown.request_id,
                )
                # Breakdown and work order already committed; do not fail creation.

        return jsonify({
            "request_id": breakdown.request_id,
            "wo_id": work_order.wo_id,
            "priority": priority,
            "due_by": due_by.isoformat()
        }), 201


@api.route("/notifications", methods=["GET"])
def list_notifications():
    with SessionLocal() as session:
        query = session.query(SupervisorNotification).order_by(
            SupervisorNotification.created_at.desc()
        )
        if request.args.get("unread") == "true":
            query = query.filter(SupervisorNotification.is_read.is_(False))
        rows = query.all()
        return jsonify([
            {
                "id": n.id,
                "breakdown_id": n.breakdown_id,
                "work_order_id": n.work_order_id,
                "notification_type": n.notification_type,
                "message": n.message,
                "created_at": n.created_at.isoformat(),
                "is_read": n.is_read,
            }
            for n in rows
        ]), 200


@api.route("/work-orders", methods=["GET"])
def list_work_orders():
    with SessionLocal() as session:
        query = select(WorkOrder, BreakdownRequest, Asset).join(
            BreakdownRequest,
            WorkOrder.request_id == BreakdownRequest.request_id
        ).join(
            Asset,
            WorkOrder.asset_id == Asset.asset_id
        )

        if request.args.get("status"):
            query = query.where(
                WorkOrder.status == request.args["status"]
            )

        if request.args.get("priority"):
            query = query.where(
                BreakdownRequest.priority == request.args["priority"]
            )

        if request.args.get("wo_id"):
            query = query.where(
                WorkOrder.wo_id == request.args["wo_id"]
            )

        if request.args.get("asset_id"):
            query = query.where(
                WorkOrder.asset_id == request.args["asset_id"]
            )

        if request.args.get("asset_class"):
            query = query.where(
                Asset.asset_class == request.args["asset_class"]
            )

        if request.args.get("technician_id"):
            query = query.where(
                WorkOrder.technician_id == request.args["technician_id"]
            )

        try:
            created_from = request.args.get("created_from")
            created_to = request.args.get("created_to")

            if created_from:
                start_date = date.fromisoformat(created_from)
                query = query.where(
                    BreakdownRequest.created_at >= start_date
                )

            if created_to:
                end_date = date.fromisoformat(created_to) + timedelta(days=1)
                query = query.where(
                    BreakdownRequest.created_at < end_date
                )

        except ValueError:
            return jsonify({"error": "Invalid date format. Use YYYY-MM-DD"}), 422

        query = query.order_by(BreakdownRequest.created_at.desc())

        results = session.execute(query).all()

        return jsonify([
            {
                "wo_id": wo.wo_id,
                "request_id": wo.request_id,
                "asset_id": wo.asset_id,
                "technician_id": wo.technician_id,
                "status": wo.status,
                "priority": br.priority,
                "due_by": wo.due_by.isoformat(),
                "created_at": br.created_at.isoformat(),
                "response_time_minutes": (
                    (wo.started_at - br.created_at).total_seconds() / 60
                    if wo.started_at else None
                ),
                "asset_class": asset.asset_class
            }
            for wo, br, asset in results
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

        required_skills = derive_skill_required(asset.energy_types or [])

        if not required_skills:
            return jsonify({"error": "Unsupported or missing energy types"}), 422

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

        if not breakdown:
            return jsonify({"error": "Breakdown request not found"}), 404

        selected = dispatch_technician(
            technician_list,
            required_skills,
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

        if not asset:
            return jsonify({"error": "Asset not found"}), 404

        energy_types = asset.energy_types or []

        lockout_required = any(
            energy in ["electrical", "mechanical", "hydraulic"]
            for energy in energy_types
        )

        if lockout_required:
            lock_number = data.get("lock_number")

            if (
                not isinstance(lock_number, str)
                or not lock_number.strip()
                or data.get("lock_out_confirmed") is not True
            ):
                return jsonify({
                    "error": "Valid lock-out confirmation and lock number required"
                }), 422

            wo.lock_out_confirmed = True
            wo.lock_number = lock_number.strip()

        wo.status = "in_progress"
        wo.started_at = datetime.now()

        session.commit()

        return jsonify({"status": wo.status}), 200


@api.route("/work-orders/<wo_id>/parts", methods=["POST"])
def issue_part(wo_id):
    data = request.get_json(silent=True) or {}

    if not data.get("part_no") or data.get("qty") is None or data.get("unit_cost") is None:
        return jsonify({"error": "Missing required fields"}), 400

    # Validate unit_cost is not negative or non-numeric
    if data.get("unit_cost") is not None:
        try:
            unit_cost_val = float(data["unit_cost"])
            if unit_cost_val < 0 or not math.isfinite(unit_cost_val):
                return jsonify({"error": "Unit cost cannot be negative or infinite"}), 422
        except (ValueError, TypeError):
            return jsonify({"error": "Unit cost must be a valid number"}), 422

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


@api.route("/work-orders/<wo_id>/resume", methods=["POST"])
def resume_work_order_api(wo_id):
    with SessionLocal() as session:
        wo = session.get(WorkOrder, wo_id)

        if not wo:
            return jsonify({"error": "Work order not found"}), 404

        if wo.status != "waiting_parts":
            return jsonify({"error": "Work order must be waiting for parts to resume"}), 409

        wo.status = "in_progress"
        session.commit()

        return jsonify({"status": wo.status}), 200


@api.route("/work-orders/<wo_id>/complete", methods=["POST"])
def complete_work_order(wo_id):
    data = request.get_json(silent=True) or {}

    if not data.get("action_taken"):
        return jsonify({"error": "Action taken is required"}), 400

    with SessionLocal() as session:
        wo = session.get(WorkOrder, wo_id)

        if not wo:
            return jsonify({"error": "Work order not found"}), 404

        if wo.status != "in_progress":
            return jsonify({"error": "Work order must be in progress to complete"}), 409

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

        if not asset:
            return jsonify({"error": "Asset not found"}), 404

        cause_code = data["cause_code"].strip().casefold()

        valid_codes = {
            code.casefold(): code
            for code in asset.cause_codes
        }

        if cause_code not in valid_codes:
            return jsonify({"error": "Invalid cause code"}), 422

        cause_code = valid_codes[cause_code]

        root_cause = data.get("root_cause_text")

        if root_cause is not None and not isinstance(root_cause, str):
            return jsonify({"error": "Root cause must be a string"}), 422

        if not breakdown:
            return jsonify({"error": "Breakdown request not found"}), 404

        if breakdown.priority in ["P1", "P2"] and (root_cause is None or not root_cause.strip()):
            return jsonify({"error": "Root cause is required"}), 422

        if root_cause is not None:
            root_cause = root_cause.strip()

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
        mttr_query = session.query(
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

        wo_details_query = session.query(
            WorkOrder.wo_id,
            WorkOrder.asset_id,
            Asset.asset_class,
            RepairRecord.cause_code,
            RepairRecord.downtime_min,
            WorkOrder.closed_at
        ).join(
            RepairRecord,
            WorkOrder.wo_id == RepairRecord.wo_id
        ).join(
            Asset,
            WorkOrder.asset_id == Asset.asset_id
        ).filter(
            WorkOrder.status == "closed"
        )

        if asset_class:
            mttr_query = mttr_query.join(
                Asset,
                WorkOrder.asset_id == Asset.asset_id
            ).filter(Asset.asset_class == asset_class)
            wo_details_query = wo_details_query.filter(
                Asset.asset_class == asset_class
            )

        if from_date:
            try:
                from_date_parsed = datetime.fromisoformat(from_date)
            except ValueError:
                return jsonify({"error": "Invalid from date format"}), 422
            mttr_query = mttr_query.filter(
                WorkOrder.closed_at >= from_date_parsed
            )
            wo_details_query = wo_details_query.filter(
                WorkOrder.closed_at >= from_date_parsed
            )

        if to_date:
            try:
                to_date_parsed = datetime.fromisoformat(to_date)
            except ValueError:
                return jsonify({"error": "Invalid to date format"}), 422
            to_end = to_date_parsed + timedelta(days=1)
            mttr_query = mttr_query.filter(
                WorkOrder.closed_at < to_end
            )
            wo_details_query = wo_details_query.filter(
                WorkOrder.closed_at < to_end
            )

        mttr, count = mttr_query.one()

        wo_details = wo_details_query.all()

        return jsonify({
            "mttr_min": round(float(mttr or 0), 2),
            "count": count,
            "wo_details": [
                {
                    "wo_id": row.wo_id,
                    "asset_id": row.asset_id,
                    "asset_class": row.asset_class,
                    "cause_code": row.cause_code,
                    "downtime_min": row.downtime_min,
                    "closed_at": row.closed_at.isoformat() if row.closed_at else None
                }
                for row in wo_details
            ]
        }), 200
    

@api.route("/reports/repeats", methods=["GET"])
def repeat_failure_report():
    days_raw = request.args.get("days", default=None)
    if days_raw is not None:
        try:
            days = int(days_raw)
        except ValueError:
            return jsonify({"error": "Days must be a valid integer"}), 422
    else:
        days = 30

    if days < 1:
        return jsonify({"error": "Days must be at least 1"}), 422

    with SessionLocal() as session:
        # Get closed work orders with their breakdown requests and repair records
        results = session.query(
            WorkOrder.asset_id,
            RepairRecord.cause_code,
            WorkOrder.wo_id,
            BreakdownRequest.created_at
        ).join(
            RepairRecord,
            WorkOrder.wo_id == RepairRecord.wo_id
        ).join(
            BreakdownRequest,
            WorkOrder.request_id == BreakdownRequest.request_id
        ).filter(
            WorkOrder.status == "closed"
        ).all()

        # Group by (asset_id, cause_code) and do pairwise comparison
        # using BreakdownRequest.created_at per BRD F-07/R-07
        from collections import defaultdict
        failure_groups = defaultdict(list)

        for row in results:
            key = (row.asset_id, row.cause_code)
            failure_groups[key].append({
                "wo_id": row.wo_id,
                "created_at": row.created_at
            })

        repeat_failures = []

        for (asset_id, cause_code), records in failure_groups.items():
            # Sort by created_at for pairwise comparison
            sorted_records = sorted(records, key=lambda r: r["created_at"])

            # Check all pairs within the 30-day window
            repeat_wo_ids = set()

            for i in range(len(sorted_records)):
                for j in range(i + 1, len(sorted_records)):
                    difference = sorted_records[j]["created_at"] - sorted_records[i]["created_at"]
                    if difference <= timedelta(days=days):
                        repeat_wo_ids.add(sorted_records[i]["wo_id"])
                        repeat_wo_ids.add(sorted_records[j]["wo_id"])
                    else:
                        # Since sorted, if this pair is outside the window,
                        # subsequent pairs will also be outside (but not guaranteed,
                        # so we continue checking all pairs)
                        pass

            if repeat_wo_ids:
                repeat_failures.append({
                    "asset_id": asset_id,
                    "cause_code": cause_code,
                    "work_orders": [
                        {
                            "wo_id": record["wo_id"],
                            "created_at": record["created_at"].isoformat()
                        }
                        for record in sorted_records
                        if record["wo_id"] in repeat_wo_ids
                    ]
                })

        return jsonify(repeat_failures), 200
    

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