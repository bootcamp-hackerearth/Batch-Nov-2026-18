from typing import Any

import requests

URL_ITEM = 'https://jsonplaceholder.typicode.com/posts/1'
URL_LIST = 'https://jsonplaceholder.typicode.com/posts'


def main() -> None:
    # 1. Inspect every part of a GET request and response
    resp = requests.get(URL_ITEM, timeout=5)
    print('Request Method :', resp.request.method)
    print('Request URL    :', resp.request.url)
    print('Request Headers:', dict(resp.request.headers))
    print('Status Line    :', resp.status_code, resp.reason)
    print('Response Headers:', dict(resp.headers))
    print('Response Body  :', resp.json())

    # 2. Compare POST with json= vs data=
    payload: dict[str, Any] = {'title': 'HTTP Study', 'body': 'Testing headers', 'userId': 1}
    r_json = requests.post(URL_LIST, json=payload, timeout=5)
    r_data = requests.post(URL_LIST, data=payload, timeout=5)

    print('\nPOST json= Content-Type:', r_json.request.headers.get('Content-Type'))
    print('POST data= Content-Type:', r_data.request.headers.get('Content-Type'))

    # Difference:
    # - json= serialises the dict as JSON and sets Content-Type: application/json.
    # - data= sends form-encoded text and sets Content-Type: application/x-www-form-urlencoded.

    # 3. Response & request format headers:
    # - Response Content-Type ('application/json; charset=utf-8') tells us the returned body format.
    # - Request Accept ('application/json') tells the server what format we want back.

    # Stretch: ask for XML via Accept header
    r_xml = requests.get(URL_ITEM, headers={'Accept': 'application/xml'}, timeout=5)
    print('\nStretch Accept=XML -> Response Content-Type:', r_xml.headers.get('Content-Type'))
    # Content negotiation predicts the server returns XML (or 406 Not Acceptable if unsupported).
    # jsonplaceholder ignores Accept and still returns application/json.


if __name__ == '__main__':
    main()

# Reflection:
# Printing resp.request shows the exact method, URL, headers, and Content-Type that Python
# actually sent over the wire. When an API call fails, this lets us rule out client-side
# bugs (like forgetting json= or sending a bad query string) before blaming the server.
