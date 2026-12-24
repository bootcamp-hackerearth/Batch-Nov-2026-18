from api import create_app
from api.routes.trainees import TRAINEES, Trainee

client = create_app('config.TestConfig').test_client()
TRAINEES.extend([Trainee(3, 'Carol', 71), Trainee(4, 'Dave', 88)])   # 3 passing, 1 failing


def buggy_list(status, page, per_page):
    """DELIBERATELY WRONG: paginates first, then filters the page."""
    start = (page - 1) * per_page
    page_items = TRAINEES[start:start + per_page]                        # paginate...
    if status == 'passing':
        page_items = [t for t in page_items if t.score >= 60]            # ...then filter
    return {'data': [t.name for t in page_items], 'page': page,
            'per_page': per_page, 'total': len(TRAINEES)}                # total = WHOLE store


def show(label, body):
    names = [d['name'] for d in body['data']] if body['data'] and isinstance(body['data'][0], dict) else body['data']
    print(f"{label:<14} data={names} page={body['page']} per_page={body['per_page']} total={body['total']}")


print('--- WRONG order (paginate, then filter) ?status=passing&per_page=1 ---')
show('page 1', buggy_list('passing', 1, 1))
show('page 2', buggy_list('passing', 2, 1))     # Bob fails -> EMPTY page although more passing exist

print('--- CORRECT order (filter, then paginate) ---')
for p in (1, 2, 3, 4):
    show(f'page {p}', client.get(f'/api/v1/trainees?status=passing&page={p}&per_page=1').get_json())
print('--- no filter ---')
show('page 1', client.get('/api/v1/trainees?page=1&per_page=2').get_json())
show('page 2', client.get('/api/v1/trainees?page=2&per_page=2').get_json())
