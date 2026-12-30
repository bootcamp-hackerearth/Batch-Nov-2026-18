
from flask import Blueprint, request, jsonify
from sqlalchemy import select

from database import SessionLocal
from models import BreakdownRequest, WorkOrder
from intake.request import create_breakdown_request
from workorders.dispatch import assign_technician
from workorders.lifecycle import start_work
from workorders.parts import issue_part
from workorders.repair import complete_work, close_work
from reports.mttr import get_mttr
from reports.repeats import get_repeat_failures

api = Blueprint("api", __name__, url_prefix="/api/v1")


@api.route("/breakdowns", methods=["POST"])
def raise_breakdown():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON request"}), 400

    required_fields = [
        "asset_id", "reported_by", "symptom",
        "safety_impact", "production_impact"
    ]

    if any(field not in data for field in required_fields):
        return jsonify({"error": "Missing required fields"}), 400

    if data["safety_impact"] not in ["none", "minor", "major"]:
        return jsonify({"error": "Invalid safety impact"}), 422

    if data["production_impact"] not in ["none", "partial", "line_down"]:
        return jsonify({"error": "Invalid production impact"}), 422

    if not isinstance(data["asset_id"], str) or not data["asset_id"].strip():
        return jsonify({"error": "Invalid asset_id"}), 422

    if not isinstance(data["reported_by"], str) or not data["reported_by"].strip():
        return jsonify({"error": "Invalid reported_by"}), 422

    if (
        not isinstance(data["symptom"], str)
        or not data["symptom"].strip()
        or len(data["symptom"]) > 500
    ):
        return jsonify({"error": "Invalid symptom"}), 422

    db = SessionLocal()

    try:
        result = create_breakdown_request(
            db=db,
            asset_id=data["asset_id"],
            reported_by=data["reported_by"],
            symptom=data["symptom"],
            safety_impact=data["safety_impact"],
            production_impact=data["production_impact"]
        )

        result["due_by"] = result["due_by"].isoformat()

        return jsonify(result), 201

    except ValueError as error:
        message = str(error)

        if message == "Asset not found":
            return jsonify({"error": message}), 404

        return jsonify({"error": message}), 422

    finally:
        db.close()


@api.route("/work-orders", methods=["GET"])
def get_work_orders():
    status = request.args.get("status")
    priority = request.args.get("priority")

    
    valid_statuses = [
        "new",
        "assigned",
        "in_progress",
        "waiting_parts",
        "completed",
        "closed"
    ]

    
    valid_priorities = ["P1", "P2", "P3", "P4"]

    
    if status and status not in valid_statuses:
        return jsonify({"error": "Invalid status"}), 422

    
    if priority and priority not in valid_priorities:
        return jsonify({"error": "Invalid priority"}), 422

    db = SessionLocal()

    try:
        query = select(WorkOrder)

        
        if status:
            query = query.where(
                WorkOrder.status == status
            )

        
        if priority:
            query = (
                query
                .join(
                    BreakdownRequest,
                    WorkOrder.request_id == BreakdownRequest.request_id
                )
                .where(
                    BreakdownRequest.priority == priority
                )
            )

        work_orders = db.execute(query).scalars().all()

        result = []

        for order in work_orders:
            result.append({
                "wo_id": order.wo_id,
                "request_id": order.request_id,
                "asset_id": order.asset_id,
                "status": order.status,
                "skill_required": order.skill_required,
                "technician_id": order.technician_id,
                "due_by": order.due_by.isoformat()
            })

        return jsonify(result), 200

    finally:
        db.close()



@api.route("/work-orders/<wo_id>/assign", methods=["POST"])
def assign_work_order(wo_id):
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON request"}), 400

    current_shift = data.get("current_shift")

    if current_shift not in ["A", "B", "C"]:
        return jsonify({
            "error": "A valid current_shift is required"
        }), 400

    db = SessionLocal()

    try:
        technician_id = assign_technician(
            db,
            wo_id,
            current_shift
        )

        if technician_id is None:
            return jsonify({
                "error": "No qualified technician available"
            }), 409

        return jsonify({
            "technician_id": technician_id
        }), 200

    except ValueError as error:
        return jsonify({"error": str(error)}), 404

    finally:
        db.close()



@api.route("/work-orders/<wo_id>/start", methods=["POST"])
def start_work_order(wo_id):
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON request"}), 400

    if "lock_out_confirmed" not in data or "lock_number" not in data:
        return jsonify({"error": "Missing lock-out details"}), 400

    if not isinstance(data["lock_out_confirmed"], bool):
        return jsonify({
            "error": "lock_out_confirmed must be a Boolean"
        }), 422

    if not isinstance(data["lock_number"], str) or not data["lock_number"].strip():
        return jsonify({"error": "Invalid lock_number"}), 422

    db = SessionLocal()

    try:
        result = start_work(
            db,
            wo_id,
            data["lock_out_confirmed"],
            data["lock_number"].strip()
        )

        return jsonify(result), 200

    except ValueError as error:
        message = str(error)

        if message == "Work order not found":
            return jsonify({"error": message}), 404

        return jsonify({"error": message}), 422

    finally:
        db.close()



@api.route("/work-orders/<wo_id>/parts", methods=["POST"])
def record_part_issue(wo_id):
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON request"}), 400

    required_fields = ["part_no", "qty", "unit_cost"]

    if any(field not in data for field in required_fields):
        return jsonify({"error": "Missing required fields"}), 400

    if not isinstance(data["part_no"], str) or not data["part_no"].strip():
        return jsonify({"error": "Invalid part_no"}), 422

    if not isinstance(data["qty"], int) or isinstance(data["qty"], bool):
        return jsonify({"error": "Quantity must be an integer"}), 422

    if data["qty"] < 1:
        return jsonify({"error": "Quantity must be at least 1"}), 422

    unit_cost = data["unit_cost"]

    if (
        not isinstance(unit_cost, (int, float))
        or isinstance(unit_cost, bool)
        or unit_cost < 0
    ):
        return jsonify({"error": "Invalid unit_cost"}), 422

    db = SessionLocal()

    try:
        result = issue_part(
            db,
            wo_id,
            data["part_no"].strip(),
            data["qty"],
            unit_cost
        )

        return jsonify(result), 201

    except LookupError as error:
        return jsonify({"error": str(error)}), 404

    except ValueError as error:
        return jsonify({"error": str(error)}), 409

    finally:
        db.close()

@api.route("/work-orders/<wo_id>/complete", methods=["POST"])
def complete_work_order(wo_id):
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON body"}), 400

    if "action_taken" not in data:
        return jsonify({"error": "action_taken is required"}), 400

    if not isinstance(data["action_taken"], str) or not data["action_taken"].strip():
        return jsonify({"error": "action_taken must be a non-empty string"}), 422

    db = SessionLocal()

    try:
        result = complete_work(
            db,
            wo_id,
            data["action_taken"].strip()
        )
        return jsonify(result), 200

    except LookupError as error:
        return jsonify({"error": str(error)}), 404

    except ValueError as error:
        return jsonify({"error": str(error)}), 409

    finally:
        db.close()


@api.route("/work-orders/<wo_id>/close", methods=["POST"])
def close_work_order(wo_id):
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON body"}), 400

    required_fields = ["cause_code", "downtime_min"]

    if any(field not in data for field in required_fields):
        return jsonify({"error": "cause_code and downtime_min are required"}), 422

    if not isinstance(data["cause_code"], str) or not data["cause_code"].strip():
        return jsonify({"error": "cause_code must be a non-empty string"}), 422

    downtime_min = data["downtime_min"]

    if not isinstance(downtime_min, int) or isinstance(downtime_min, bool):
        return jsonify({"error": "downtime_min must be an integer"}), 422

    if downtime_min < 0:
        return jsonify({"error": "downtime_min cannot be negative"}), 422

    root_cause_text = data.get("root_cause_text")

    if root_cause_text is not None and not isinstance(root_cause_text, str):
        return jsonify({"error": "root_cause_text must be a string"}), 422

    db = SessionLocal()

    try:
        result = close_work(
            db,
            wo_id,
            data["cause_code"].strip(),
            downtime_min,
            root_cause_text.strip() if root_cause_text else None
        )
        return jsonify(result), 200

    except LookupError as error:
        return jsonify({"error": str(error)}), 404

    except ValueError as error:
        message = str(error)

        if message in [
            "Invalid cause code",
            "Root cause is required for P1 and P2"
        ]:
            return jsonify({"error": message}), 422

        return jsonify({"error": message}), 409

    finally:
        db.close()


@api.route("/reports/mttr", methods=["GET"])
def mttr_report():
    asset_class = request.args.get("asset_class")
    from_date = request.args.get("from")
    to_date = request.args.get("to")

    if asset_class and asset_class not in ["A", "B", "C"]:
        return jsonify({"error": "Invalid asset_class"}), 400

    db = SessionLocal()

    try:
        result = get_mttr(
            db,
            asset_class=asset_class,
            from_date=from_date,
            to_date=to_date
        )
        return jsonify(result), 200

    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    finally:
        db.close()


@api.route("/reports/repeats", methods=["GET"])
def repeat_failure_report():
    raw_days = request.args.get("days", "30")

    try:
        days = int(raw_days)
    except (TypeError, ValueError):
        return jsonify({"error": "days must be an integer"}), 400

    if days < 1:
        return jsonify({"error": "days must be greater than 0"}), 400

    db = SessionLocal()

    try:
        result = get_repeat_failures(db, days=days)
        return jsonify(result), 200

    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    finally:
        db.close()