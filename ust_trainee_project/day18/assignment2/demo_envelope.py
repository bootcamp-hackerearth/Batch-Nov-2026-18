import json

from api import create_app
from api.routes.trainees import TRAINEES

app = create_app('config.TestConfig')
client = app.test_client()

print('--- Task 1: same envelope keys on success and error ---')
ok = client.post('/api/v1/trainees', json={'name': 'Carol', 'score': 71})
bad = client.post('/api/v1/trainees', json={'name': 'Dave', 'score': 500})
print('SUCCESS', ok.status_code, json.dumps(ok.get_json()))
print('ERROR  ', bad.status_code, json.dumps(bad.get_json()))
print('same keys?', set(ok.get_json()) == set(bad.get_json()) == {'status', 'data', 'message'})

print('--- Task 2: serialising the dataclass ---')
try:
    json.dumps(TRAINEES[0])
except TypeError as exc:
    print('json.dumps(TRAINEES[0]) -> TypeError:', exc)
with app.app_context():
    from flask import jsonify
    print('jsonify(TRAINEES[0]) (Flask 3 handles dataclasses itself) ->', jsonify(TRAINEES[0]).get_json())
print('to_dict()               ->', TRAINEES[0].to_dict())
print('GET /trainees/1 (route) ->', client.get('/api/v1/trainees/1').get_json())
