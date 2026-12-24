
from flask import jsonify


def success(data=None, message=None, code=200):
    response = {
        "status": "success",
        "data": data,
        "message": message
    }

    return jsonify(response), code


def failure(message, code=400):
    response = {
        "status": "error",
        "data": None,
        "message": message
    }

    return jsonify(response), code
