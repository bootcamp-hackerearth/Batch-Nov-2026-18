"""Students CRUD blueprint with field validation and JSON errors (S2-T02, S2-T05, S2-T08)."""

from typing import Any

from flask import Blueprint, jsonify, request
from flask.typing import ResponseReturnValue

students_bp = Blueprint('students', __name__)

_STUDENTS: list[dict[str, Any]] = []
_NEXT_ID = 1


def reset_store() -> None:
    global _NEXT_ID
    _STUDENTS.clear()
    _STUDENTS.extend([
        {'id': 1, 'name': 'Alice', 'email': 'alice@example.com', 'score': 88},
        {'id': 2, 'name': 'Bob', 'email': 'bob@example.com', 'score': 74},
    ])
    _NEXT_ID = 3


def _find_student(student_id: int) -> dict[str, Any] | None:
    return next((s for s in _STUDENTS if s['id'] == student_id), None)


def _validate_student(data: Any, *, current_id: int | None = None) -> tuple[dict[str, Any] | None, ResponseReturnValue | None]:
    if not isinstance(data, dict):
        return None, (jsonify({'error': 'Request body must be a JSON object'}), 400)

    name = data.get('name')
    email = data.get('email')
    score = data.get('score')
    if not isinstance(name, str) or not name.strip() or len(name.strip()) > 80:
        return None, (jsonify({'error': 'name must be 1 to 80 characters'}), 422)
    if not isinstance(email, str) or '@' not in email or '.' not in email:
        return None, (jsonify({'error': 'Valid email is required'}), 422)
    if isinstance(score, bool) or not isinstance(score, int) or not (0 <= score <= 100):
        return None, (jsonify({'error': 'score must be an integer between 0 and 100'}), 422)

    clean_email = email.strip().lower()
    if any(s['email'] == clean_email and s['id'] != current_id for s in _STUDENTS):
        return None, (jsonify({'error': f'email {clean_email!r} already exists'}), 409)

    return {'name': name.strip(), 'email': clean_email, 'score': score}, None


@students_bp.route('', methods=['GET'])
def list_students() -> ResponseReturnValue:
    return jsonify(_STUDENTS), 200


@students_bp.route('/<int:student_id>', methods=['GET'])
def get_student(student_id: int) -> ResponseReturnValue:
    student = _find_student(student_id)
    if student is None:
        return jsonify({'error': f'student {student_id} not found'}), 404
    return jsonify(student), 200


@students_bp.route('', methods=['POST'])
def create_student() -> ResponseReturnValue:
    global _NEXT_ID
    cleaned, err = _validate_student(request.get_json(silent=True))
    if err or cleaned is None:
        return err  # type: ignore[return-value]

    student = {'id': _NEXT_ID, **cleaned}
    _NEXT_ID += 1
    _STUDENTS.append(student)
    return jsonify(student), 201


@students_bp.route('/<int:student_id>', methods=['PUT'])
def update_student(student_id: int) -> ResponseReturnValue:
    student = _find_student(student_id)
    if student is None:
        return jsonify({'error': f'student {student_id} not found'}), 404

    cleaned, err = _validate_student(request.get_json(silent=True), current_id=student_id)
    if err or cleaned is None:
        return err  # type: ignore[return-value]

    student.update(cleaned)
    return jsonify(student), 200


@students_bp.route('/<int:student_id>', methods=['DELETE'])
def delete_student(student_id: int) -> ResponseReturnValue:
    student = _find_student(student_id)
    if student is None:
        return jsonify({'error': f'student {student_id} not found'}), 404
    _STUDENTS.remove(student)
    return jsonify({'deleted': student_id}), 200
