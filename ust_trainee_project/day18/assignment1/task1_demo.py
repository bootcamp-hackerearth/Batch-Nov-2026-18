from flask import Flask, request

app = Flask(__name__)


@app.route('/t', methods=['POST'])
def t():
    data = request.get_json()
    print('printed on server:', data)
    return data, 200


c = app.test_client()
r = c.post('/t', json={'name': 'Alice', 'score': 92})
print('WITH body    ->', r.status_code, r.get_json())
r = c.post('/t')
print('WITHOUT body ->', r.status_code, r.status)
