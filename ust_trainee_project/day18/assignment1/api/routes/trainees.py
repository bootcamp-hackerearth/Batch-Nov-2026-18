from flask import Blueprint, request

trainees_bp = Blueprint('trainees', __name__)


def validate_trainee_payload(data: dict | None) -> str | None:
    """Return an error message, or None if the payload is valid."""
    if data is None:
        return 'request body must be valid JSON'
    if 'name' not in data or 'score' not in data:
        return 'name and score are required fields'
    if not isinstance(data['name'], str) or not data['name'].strip():
        return 'name must be a non-empty string'
    if not isinstance(data['score'], int):
        return 'score must be an integer'
    if not 0 <= data['score'] <= 100:
        return f"score must be 0-100, got {data['score']}"
    return None


@trainees_bp.route('', methods=['GET'])
def list_trainees():
    return {'data': []}


@trainees_bp.route('', methods=['POST'])
def create_trainee():
    # silent=True -> returns None for a missing/invalid body instead of
    # raising 415/400 (Flask 3 behaviour, see Task 1 notes below).
    data = request.get_json(silent=True)
    print(data)
    error = validate_trainee_payload(data)
    if error:
        return {'error': error}, 400
    return data, 200            # echoed back unchanged for now (create comes later)


# ---------------------------------------------------------------------------
# TASK 1 - get_json() with and without a body (from task1_demo.py)
# ---------------------------------------------------------------------------
# Task 1 version of the route:  data = request.get_json(); print(data); return data, 200
#   WITH body    (requests.post(url, json={...}))  -> 200, the same dict echoed back
#   WITHOUT body (requests.post(url))              -> 415 Unsupported Media Type
# In Flask 3 a plain get_json() RAISES instead of returning None when the body
# is missing or not JSON (the study notes say None). Using
# get_json(silent=True) gives the documented None, which the validator then
# turns into a clean 400 - which is what the final route above does.
#
# Recorded output of task1_demo.py:
# WITH body    -> 200 {'name': 'Alice', 'score': 92}
# WITHOUT body -> 415 415 UNSUPPORTED MEDIA TYPE
#
# ---------------------------------------------------------------------------
# TASK 2 - validation rules, each firing independently (from demo_validation.py)
# ---------------------------------------------------------------------------
# valid payload              -> 200 {'name': 'Alice', 'score': 92}
# no body at all             -> 400 {'error': 'request body must be valid JSON'}
# rule: fields present       -> 400 {'error': 'name and score are required fields'}
# rule: name non-empty str   -> 400 {'error': 'name must be a non-empty string'}
# rule: score is an int      -> 400 {'error': 'score must be an integer'}
# rule: score in 0-100       -> 400 {'error': 'score must be 0-100, got 200'}
