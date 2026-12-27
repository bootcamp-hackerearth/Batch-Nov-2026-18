from flask import Flask, jsonify

app = Flask(__name__)


@app.get("/")
def index():
    """One GET route that returns a JSON object."""
    return jsonify({"message": "Hello from my Flask app!", "day": 17})


if __name__ == "__main__":
    # Only used by `python app.py`; the `flask run` command above ignores this.
    app.run()


# ---------------------------------------------------------------------------
# Run A: `flask --app app run --debug`
# * Serving Flask app 'app'
#  * Debug mode: on
# WARNING: This is a development server. Do not use it in a production deployment. Use a production WSGI server instead.
#  * Running on http://127.0.0.1:5000
# Press CTRL+C to quit
#  * Restarting with stat
#  * Debugger is active!
#  * Debugger PIN: 315-754-411
# 127.0.0.1 - - [10/Dec/2026 14:55:29] "GET / HTTP/1.1" 200 -
#  * Detected change in 'C:\\Users\\wisecat\\Documents\\Sprint_2_Assignments\\Day_17\\app.py', reloading
#  * Restarting with stat
#  * Debugger is active!
#  * Debugger PIN: 315-754-411
# 127.0.0.1 - - [10/Dec/2026 14:55:56] "GET / HTTP/1.1" 200 -
#
# Run B: `flask --app app run`   (same file, no --debug)
#
#  * Serving Flask app 'app'
#  * Debug mode: off
# WARNING: This is a development server. Do not use it in a production deployment. Use a production WSGI server instead.
#  * Running on http://127.0.0.1:5000
# Press CTRL+C to quit
# ---------------------------------------------------------------------------
