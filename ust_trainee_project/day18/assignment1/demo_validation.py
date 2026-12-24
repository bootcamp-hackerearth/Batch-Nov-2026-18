from api import create_app

client = create_app('config.TestConfig').test_client()

cases = [
    ('valid payload',            {'name': 'Alice', 'score': 92}),
    ('no body at all',           None),
    ('rule: fields present',     {}),
    ('rule: name non-empty str', {'name': '  ', 'score': 50}),
    ('rule: score is an int',    {'name': 'Alice', 'score': '92'}),
    ('rule: score in 0-100',     {'name': 'Alice', 'score': 200}),
]
for label, body in cases:
    resp = client.post('/api/v1/trainees', json=body) if body is not None else client.post('/api/v1/trainees')
    print(f'{label:<26} -> {resp.status_code} {resp.get_json()}')
