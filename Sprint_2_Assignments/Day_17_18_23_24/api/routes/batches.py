from flask import Blueprint, jsonify, request

batches_bp = Blueprint("batches", __name__)


@batches_bp.route("", methods=["GET"])
def list_batches():
    print(f"GET  {request.path}")
    return jsonify(
        {
            "route": "batches-list",
            "method": request.method,
            "path": request.path,
            "batches": [],
        }
    ), 200


# ---------------------------------------------------------------------------
# Proof: the trainees_bp.before_request hook does NOT run for this Blueprint.
#
# Server stdout (the hook prints with flush=True):
#
#   [trainees_bp] GET /api/v1/trainees
#   GET  /api/v1/trainees?status=None
#   [trainees_bp] GET /api/v1/trainees/7
#
# GET /api/v1/batches -> 200
#   {"batches": [], "method": "GET", "path": "/api/v1/batches",
#    "route": "batches-list"}
#
# ...and no "[trainees_bp] GET /api/v1/batches" line appeared. The access log
# proves the batches request really was served:
#
#   127.0.0.1 - - "GET /api/v1/batches HTTP/1.1" 200 -
#
# Flask runs a Blueprint's before_request only for endpoints owned by that
# Blueprint, so batches_bp never enters the trainees hook.
# ---------------------------------------------------------------------------
