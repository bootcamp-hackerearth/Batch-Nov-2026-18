
from flask import Blueprint, request, jsonify
from sqlalchemy import select

from database import SessionLocal
from models import BreakdownRequest, WorkOrder
from intake.request import create_breakdown_request
from workorders.dispatch import assign_technician
from workorders.lifecycle import start_work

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

    if not isinstance(data["symptom"], str) or len(data["symptom"]) > 500:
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
        return jsonify({"error": str(error)}), 404

    finally:
        db.close()


@api.route("/work-orders", methods=["GET"])
def get_work_orders():
    status = request.args.get("status")
    priority = request.args.get("priority")

    db = SessionLocal()

    try:
        query = select(WorkOrder)

        if status:
            query = query.where(WorkOrder.status == status)

        if priority:
            query = (
                query
                .join(
                    BreakdownRequest,
                    WorkOrder.request_id == BreakdownRequest.request_id
                )
                .where(BreakdownRequest.priority == priority)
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
    data = request.get_json(silent=True) or {}

    current_shift = data.get("current_shift")

    if current_shift not in ["A", "B", "C"]:
        return jsonify({"error": "A valid current_shift is required"}), 400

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

    db = SessionLocal()

    try:
        result = start_work(
            db,
            wo_id,
            data["lock_out_confirmed"],
            data["lock_number"]
        )

        return jsonify(result), 200

    except ValueError as error:
        message = str(error)

        if message == "Work order not found":
            return jsonify({"error": message}), 404

        return jsonify({"error": message}), 422

    finally:
        db.close()
