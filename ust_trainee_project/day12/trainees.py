from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

from flask import Blueprint, jsonify, request

trainees_bp = Blueprint("trainees", __name__, url_prefix="/trainees")


@dataclass
class Trainee:
    """In-memory trainee model with ISO timestamp serialization."""

    id: int
    name: str
    score: int
    joined: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> dict[str, Any]:
        """Convert trainee record into a JSON-serializable dictionary."""
        return {
            "id": self.id,
            "name": self.name,
            "score": self.score,
            "joined": self.joined.isoformat(),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any], trainee_id: int) -> "Trainee":
        """Create a Trainee instance from validated payload data."""
        return cls(
            id=trainee_id,
            name=str(data["name"]).strip(),
            score=int(data["score"]),
        )


TRAINEES: list[Trainee] = [
    Trainee(id=1, name="Alice", score=92),
    Trainee(id=2, name="Bob", score=55),
    Trainee(id=3, name="Charlie", score=78),
]
_NEXT_ID: int = 4


def success(data: Any = None, message: str | None = None, code: int = 200):
    """Return a standardized success JSON response envelope."""
    payload: dict[str, Any] = {
        "status": "success",
        "data": data,
        "message": message,
    }
    return jsonify(payload), code


def failure(message: str, code: int = 400):
    """Return a standardized error JSON response envelope."""
    payload: dict[str, Any] = {
        "status": "error",
        "data": None,
        "message": message,
    }
    return jsonify(payload), code


def validate_trainee_payload(data: Any, *, partial: bool = False) -> str | None:
    """Validate incoming trainee payload and return an error message or None."""
    if not isinstance(data, dict):
        return "request body must be valid JSON"

    if not partial and ("name" not in data or "score" not in data):
        return "name and score are required fields"

    if "name" in data:
        name = data["name"]
        if not isinstance(name, str) or not name.strip():
            return "name must be a non-empty string"
        if len(name.strip()) > 50:
            return "name must be 50 characters or fewer"

    if "score" in data:
        score = data["score"]
        if isinstance(score, bool) or not isinstance(score, int):
            return "score must be an integer, not string/bool"
        if not 0 <= score <= 100:
            return f"score must be 0-100, got {score}"

    return None


def find_trainee(trainee_id: int) -> Trainee | None:
    """Find a trainee by ID or return None if not found."""
    for trainee in TRAINEES:
        if trainee.id == trainee_id:
            return trainee
    return None


@trainees_bp.get("")
def list_trainees():
    """List trainees with optional status filter, sorting, and pagination."""
    status = request.args.get("status", "").strip().lower()
    sort_by = request.args.get("sort_by", "").strip().lower()
    page = request.args.get("page", default=1, type=int) or 1
    per_page = request.args.get("per_page", default=10, type=int) or 10

    if page < 1 or per_page < 1:
        return failure("page and per_page must be positive integers", 400)

    # Filter first, then sort, then paginate so 'total' matches filtered items.
    filtered = list(TRAINEES)
    if status == "passing":
        filtered = [t for t in filtered if t.score >= 60]
    elif status and status != "all":
        return failure(f"unsupported status filter: {status}", 400)

    if sort_by == "score":
        filtered.sort(key=lambda t: (-t.score, t.name))
    elif sort_by == "name":
        filtered.sort(key=lambda t: t.name.lower())
    elif sort_by:
        return failure(f"unsupported sort_by value: {sort_by}", 400)

    total = len(filtered)
    start = (page - 1) * per_page
    end = start + per_page
    paginated = [t.to_dict() for t in filtered[start:end]]

    return jsonify(
        {
            "status": "success",
            "data": paginated,
            "message": None,
            "page": page,
            "per_page": per_page,
            "total": total,
        }
    ), 200


@trainees_bp.get("/<int:trainee_id>")
def get_trainee(trainee_id: int):
    """Retrieve a single trainee by ID."""
    trainee = find_trainee(trainee_id)
    if trainee is None:
        return failure("trainee not found", 404)
    return success(data=trainee.to_dict(), code=200)


@trainees_bp.post("")
def create_trainee():
    """Create a new trainee record after payload validation."""
    data = request.get_json(silent=True)
    error = validate_trainee_payload(data, partial=False)
    if error is not None:
        return failure(error, 400)

    assert isinstance(data, dict)
    clean_name = str(data["name"]).strip()
    if any(t.name.lower() == clean_name.lower() for t in TRAINEES):
        return failure("trainee already exists", 409)

    global _NEXT_ID
    new_trainee = Trainee.from_dict(data, _NEXT_ID)
    _NEXT_ID += 1
    TRAINEES.append(new_trainee)
    return success(data=new_trainee.to_dict(), message="trainee created", code=201)


@trainees_bp.put("/<int:trainee_id>")
def replace_trainee(trainee_id: int):
    """Replace an existing trainee record using a full validated payload."""
    trainee = find_trainee(trainee_id)
    if trainee is None:
        return failure("trainee not found", 404)

    data = request.get_json(silent=True)
    error = validate_trainee_payload(data, partial=False)
    if error is not None:
        return failure(error, 400)

    assert isinstance(data, dict)
    trainee.name = str(data["name"]).strip()
    trainee.score = int(data["score"])
    return success(data=trainee.to_dict(), message="trainee replaced", code=200)


@trainees_bp.patch("/<int:trainee_id>")
def update_trainee(trainee_id: int):
    """Partially update supplied fields on an existing trainee record."""
    trainee = find_trainee(trainee_id)
    if trainee is None:
        return failure("trainee not found", 404)

    data = request.get_json(silent=True)
    error = validate_trainee_payload(data, partial=True)
    if error is not None:
        return failure(error, 400)

    assert isinstance(data, dict)
    if "name" in data:
        trainee.name = str(data["name"]).strip()
    if "score" in data:
        trainee.score = int(data["score"])
    return success(data=trainee.to_dict(), message="trainee updated", code=200)


@trainees_bp.delete("/<int:trainee_id>")
def delete_trainee(trainee_id: int):
    """Delete a trainee record by ID and return 204 with no content."""
    trainee = find_trainee(trainee_id)
    if trainee is None:
        return failure("trainee not found", 404)

    TRAINEES.remove(trainee)
    return "", 204