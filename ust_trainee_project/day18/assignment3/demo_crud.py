from api import create_app

c = create_app('config.TestConfig').test_client()


def show(label, resp):
    body = resp.get_json(silent=True)
    print(f'{label:<34} -> {resp.status_code} {body if body is not None else "(empty body)"}')


print('--- the five operations + 404s ---')
show('GET    /trainees',            c.get('/api/v1/trainees'))
show('GET    /trainees/1',          c.get('/api/v1/trainees/1'))
show('GET    /trainees/99',         c.get('/api/v1/trainees/99'))
show('POST   /trainees (valid)',    c.post('/api/v1/trainees', json={'name': 'Carol', 'score': 71}))
show('POST   /trainees (invalid)',  c.post('/api/v1/trainees', json={'name': 'Carol'}))
show('PUT    /trainees/3 (full)',   c.put('/api/v1/trainees/3', json={'name': 'Carol B', 'score': 75}))
show('PUT    /trainees/99',         c.put('/api/v1/trainees/99', json={'name': 'X', 'score': 1}))
show('PATCH  /trainees/99',         c.patch('/api/v1/trainees/99', json={'score': 1}))
show('DELETE /trainees/3',          c.delete('/api/v1/trainees/3'))
show('DELETE /trainees/3 (again)',  c.delete('/api/v1/trainees/3'))

print('--- SAME partial body {"score": 85} to PUT and PATCH on trainee 1 ---')
show('PUT   /trainees/1 {score: 85}',   c.put('/api/v1/trainees/1', json={'score': 85}))
show('PATCH /trainees/1 {score: 85}',   c.patch('/api/v1/trainees/1', json={'score': 85}))
