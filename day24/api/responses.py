"""Day 18 consistent JSON response envelope helpers."""

from typing import Any

from flask import jsonify
from flask.typing import ResponseReturnValue


def success(data: Any = None, message: str = 'ok', code: int = 200) -> ResponseReturnValue:
    return jsonify({'status': 'success', 'data': data, 'message': message}), code


def failure(message: str, code: int = 400) -> ResponseReturnValue:
    return jsonify({'status': 'error', 'data': None, 'message': message}), code
