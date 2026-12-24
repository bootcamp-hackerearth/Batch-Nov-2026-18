
from flask import Blueprint, request
from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models.trainee import Trainee
from app.models.batch import Batch
from app.routes.helpers import success, failure

from app.exceptions import (
    RecordFormatError,
    ScoreRangeError,
    TraineeNotFoundError,
)

trainees_bp = Blueprint("trainees", __name__)


# Validate trainee request data
def validate_trainee_payload(data, partial=False):
    if not isinstance(data, dict):
        return "Request body must be a JSON object"

    required_fields = ["name", "email", "score", "batch_id"]

    if not partial:
        if not all(field in data for field in required_fields):
            return "name, email, score and batch_id are required fields"

    if "name" in data:
        if not isinstance(data["name"], str) or not data["name"].strip():
            return "name must be a non-empty string"

        if len(data["name"]) > 100:
            return "name must not exceed 100 characters"

    if "email" in data:
        if not isinstance(data["email"], str) or not data["email"].strip():
            return "email must be a non-empty string"

        if len(data["email"]) > 255 or "@" not in data["email"]:
            return "email must be a valid email address"

    if "score" in data:
        score = data["score"]

        if isinstance(score, bool) or not isinstance(score, int):
            return "score must be an integer"

        if not 0 <= score <= 100:
            return "score must be between 0 and 100"

    if "batch_id" in data:
        batch_id = data["batch_id"]

        if isinstance(batch_id, bool) or not isinstance(batch_id, int):
            return "batch_id must be an integer"

        if db.session.get(Batch, batch_id) is None:
            return "batch not found"

    return None


# Centralized database lookup
def find_trainee(trainee_id):
    return db.session.get(Trainee, trainee_id)


# GET ALL TRAINEES
@trainees_bp.route("", methods=["GET"])
def list_trainees():

    page = request.args.get("page", default=1, type=int)
    per_page = request.args.get("per_page", default=10, type=int)

    if page < 1 or per_page < 1 or per_page > 100:
        return failure("Invalid pagination values", 400)

    query = select(Trainee)

    # Filter passing trainees before pagination
    status = request.args.get("status")

    if status == "passing":
        query = query.where(Trainee.score >= 60)
    elif status not in (None, ""):
        return failure("Invalid status filter", 400)

    # Count the filtered records
    count_query = select(func.count()).select_from(query.subquery())
    total = db.session.scalar(count_query)

    # Apply pagination
    query = query.order_by(Trainee.id)
    query = query.limit(per_page).offset((page - 1) * per_page)

    trainees = db.session.execute(query).scalars().all()

    return success(
        data=[trainee.to_dict() for trainee in trainees],
        message="Trainees retrieved",
        code=200
    )[0], 200 if False else 200


# GET ONE TRAINEE
@trainees_bp.route("/<int:trainee_id>", methods=["GET"])
def get_trainee(trainee_id):
    trainee = db.session.get(Trainee, trainee_id)

    if trainee is None:
        raise TraineeNotFoundError(
            f"No trainee found with ID {trainee_id}"
        )

    return success(data=trainee.to_dict())


# CREATE TRAINEE
@trainees_bp.route("", methods=["POST"])
def create_trainee():

    data = request.get_json(silent=True)

    error = validate_trainee_payload(data)

    if error:
        return failure(error, 400)

    trainee = Trainee(
        name=data["name"].strip(),
        email=data["email"].strip(),
        score=data["score"],
        batch_id=data["batch_id"]
    )

    try:
        db.session.add(trainee)
        db.session.commit()

    except IntegrityError:
        db.session.rollback()
        return failure("Email already exists or database constraint failed", 409)

    except Exception:
        db.session.rollback()
        return failure("Unable to create trainee", 500)

    return success(
        data=trainee.to_dict(),
        message="Trainee created",
        code=201
    )


# PUT - FULL REPLACEMENT
@trainees_bp.route("/<int:trainee_id>", methods=["PUT"])
def replace_trainee(trainee_id):

    trainee = find_trainee(trainee_id)

    if trainee is None:
        return failure("trainee not found", 404)

    data = request.get_json(silent=True)

    error = validate_trainee_payload(data)

    if error:
        return failure(error, 400)

    trainee.name = data["name"].strip()
    trainee.email = data["email"].strip()
    trainee.score = data["score"]
    trainee.batch_id = data["batch_id"]

    try:
        db.session.commit()

    except IntegrityError:
        db.session.rollback()
        return failure("Email already exists or database constraint failed", 409)

    except Exception:
        db.session.rollback()
        return failure("Unable to update trainee", 500)

    return success(
        data=trainee.to_dict(),
        message="Trainee replaced"
    )


# PATCH - PARTIAL UPDATE
@trainees_bp.route("/<int:trainee_id>", methods=["PATCH"])
def update_trainee(trainee_id):

    trainee = find_trainee(trainee_id)

    if trainee is None:
        return failure("trainee not found", 404)

    data = request.get_json(silent=True)

    error = validate_trainee_payload(data, partial=True)

    if error:
        return failure(error, 400)

    if not data:
        return failure("At least one field is required", 400)

    for field in ["name", "email", "score", "batch_id"]:
        if field in data:
            value = data[field]

            if field in ("name", "email"):
                value = value.strip()

            setattr(trainee, field, value)

    try:
        db.session.commit()

    except IntegrityError:
        db.session.rollback()
        return failure("Email already exists or database constraint failed", 409)

    except Exception:
        db.session.rollback()
        return failure("Unable to update trainee", 500)

    return success(
        data=trainee.to_dict(),
        message="Trainee updated"
    )


# DELETE TRAINEE
@trainees_bp.route("/<int:trainee_id>", methods=["DELETE"])
def delete_trainee(trainee_id):
    trainee = db.session.get(Trainee, trainee_id)

    if trainee is None:
        raise TraineeNotFoundError(
            f"No trainee found with ID {trainee_id}"
        )

    db.session.delete(trainee)
    db.session.commit()

    return "", 204


# STRETCH TASK: GET TRAINEES BY BATCH
@trainees_bp.route("/batches/<int:batch_id>/trainees", methods=["GET"])
def get_batch_trainees(batch_id):

    batch = db.session.get(Batch, batch_id)

    if batch is None:
        return failure("batch not found", 404)

    return success(
        data=[trainee.to_dict() for trainee in batch.trainees],
        message="Batch trainees retrieved"
    )
