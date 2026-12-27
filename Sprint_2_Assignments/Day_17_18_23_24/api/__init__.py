import os

from flask import Flask, jsonify
from flask_cors import CORS

from api.errors import register_error_handlers
from api.extensions import db
from api.routes.batches import batches_bp
from api.routes.trainees import trainees_bp


def create_app(
    config_object: str = "config.DevelopmentConfig", **overrides
) -> Flask:
    """Build an app and load config by import path, e.g. config.TestConfig.

    Keyword arguments override individual config values before extensions are
    initialised, e.g. create_app("config.TestConfig", SQLALCHEMY_ECHO=True).
    """

    app = Flask(__name__)

   
    app.config.from_mapping(
        APP_TITLE="Day 17 API",
        GREETING="Hello from my Flask app!",
    )

    app.config.from_object(config_object)
    # Per-call overrides must land BEFORE db.init_app(): Flask-SQLAlchemy 3
    # builds its engine(s) during init_app, so SQLALCHEMY_ECHO set afterwards
    # would have no effect.
    app.config.update(overrides)

    # Database URI comes from .env. config.py calls load_dotenv() when the
    # config module is imported by from_object() above, so the value is already
    # in os.environ by this point. A config class may pin its own URI instead
    # (TestConfig uses in-memory SQLite) - that wins over the .env value.
    if not app.config.get("SQLALCHEMY_DATABASE_URI"):
        app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get(
            "SQLALCHEMY_DATABASE_URI", "sqlite:///library_practice.db"
        )

    # Bind the extension created in api/extensions.py to THIS app instance.
    db.init_app(app)

    # Importing the models registers Author, Book and Trainee on db.metadata,
    # so db.create_all() inside an app context knows which tables to create.
    from api import models  # noqa: F401

    app.register_blueprint(trainees_bp, url_prefix="/api/v1/trainees")
    app.register_blueprint(batches_bp, url_prefix="/api/v1/batches")

    # Global JSON error handlers: HTTP 404/500 plus the TraineeError hierarchy
    # (api/errors.py). Registered on this app instance so every blueprint and
    # the error paths of routes are covered.
    register_error_handlers(app)

    # -----------------------------------------------------------------------
    # CORS (Flask-CORS) - lets the named browser origins call /api/*.
    # -----------------------------------------------------------------------
    # Flask-CORS is installed (requirements.txt: Flask-Cors==6.0.5) and wraps
    # this Flask app so every /api/* response carries
    #     Access-Control-Allow-Origin: <the caller's origin>
    # only when the browser's Origin header matches the explicit allow-list in
    # config.Config.CORS_ORIGINS. No "*" wildcard is used anywhere.
    #
    # The allowed origins are deliberately scoped to /api/*: the plain JSON
    # route "/" stays same-origin only.
    #
    # Proof (exact browser console output and origins justification) is in the
    # comment block at the bottom of this file.
    CORS(
        app,
        resources={
            r"/api/*": {
                "origins": app.config["CORS_ORIGINS"],  # explicit list, not "*"
            }
        },
        # Methods the trainee/batch API actually exposes. Preflight OPTIONS is
        # answered by Flask-CORS; the rest are the real CRUD verbs.
        methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        # JSON request bodies need Content-Type on preflighted requests
        # (POST/PUT/PATCH with application/json). Nothing else is allowed.
        allow_headers=["Content-Type"],
        # Cache preflight results for 10 minutes to cut OPTIONS round-trips.
        max_age=600,
        # No cookies / Authorization header cross-origin, so browsers must not
        # send credentials and the API does not advertise
        # Access-Control-Allow-Credentials.
        supports_credentials=False,
    )

    @app.get("/")
    def index():
        """GET / -> JSON built from this app's own config."""
        return jsonify(
            {
                "app": app.config["APP_TITLE"],
                "message": app.config["GREETING"],
                "day": 17,
                "debug": app.config["DEBUG"],
            }
        )

    return app


# ===========================================================================
# Day 24 Assignment 3 - CORS: reproduce without Flask-CORS, then fix it
# ===========================================================================
# Setup used for the real browser-console proof (Chromium via the workspace
# browser, page = http://127.0.0.1:5500/index.html):
#
#   Terminal 1 - static HTML page on port 5500 (this is the "different origin"):
#       python -m http.server 5500 --bind 127.0.0.1 --directory cors_demo
#   Terminal 2 - Flask API on port 5055:
#       python -m flask --app run run --port 5055 --no-reload
#
# The page is cors_demo/index.html. Its exact request is:
#
#       const API_URL = "http://127.0.0.1:5055/api/v1/trainees";
#       const response = await fetch(API_URL);
#
# Different port -> different origin:
#   page origin : http://127.0.0.1:5500   (scheme + host + port)
#   API origin  : http://127.0.0.1:5055
# so the browser applies the same-origin policy and requires the API to opt in
# with an Access-Control-Allow-Origin response header.
#
# ---------------------------------------------------------------------------
# Task 1 - BEFORE Flask-CORS is installed: exact browser console errors
# ---------------------------------------------------------------------------
# Flask-CORS was not installed at this point:
#   python -c "import importlib.util; print(importlib.util.find_spec('flask_cors'))"
#   -> None
#
# Browser console (level: error), verbatim:
#
#   Access to fetch at 'http://127.0.0.1:5055/api/v1/trainees' from origin
#   'http://127.0.0.1:5500' has been blocked by CORS policy: No
#   'Access-Control-Allow-Origin' header is present on the requested resource.
#
#   Failed to load resource: net::ERR_FAILED          (source:
#                                                      http://127.0.0.1:5055/api/v1/trainees)
#
# (In the console the CORS message is one single line - it is only wrapped
# here to fit the comment width. A separate favicon.ico 404 appeared on that
# first page load before <link rel="icon" href="data:,"> was added; it is not
# part of the CORS failure.)
#
# The page's fetch() rejected, shown on screen:
#   fetch() failed: TypeError: Failed to fetch
#
# Browser network log for the request:
#   GET http://127.0.0.1:5055/api/v1/trainees  statusCode: 200  state: failed
#   failure: net::ERR_FAILED
# The Flask server DID answer 200 (its log showed "GET /api/v1/trainees ...
# 200", and curl showed Content-Length: 438) - what the browser blocked is
# JavaScript reading that response, because the response carried no
# Access-Control-Allow-Origin header. CORS does not stop the request reaching
# the server; it stops the browser from handing the response to the page.
#
# curl proof of the missing header (before the fix):
#   $ curl -s -D - -o NUL -H "Origin: http://127.0.0.1:5500" \
#          http://127.0.0.1:5055/api/v1/trainees
#   HTTP/1.1 200 OK
#   Content-Type: application/json
#   Content-Length: 438
#   (no Access-Control-Allow-Origin header)
#
# ---------------------------------------------------------------------------
# Task 2 - AFTER installing + configuring Flask-CORS: the identical fetch()
# ---------------------------------------------------------------------------
# Installed: Flask-Cors==6.0.5 (added to requirements.txt), configured above
# via CORS(app, resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}},
# methods=..., allow_headers=["Content-Type"], max_age=600,
# supports_credentials=False). The API process was restarted; the static page
# on port 5500 was reloaded in a fresh browser tab.
#
# Browser console (level: error)  -> []  (no entries at all)
# Browser console (level: warning) -> []  (no entries at all)
# Browser network log for the identical fetch():
#   GET http://127.0.0.1:5055/api/v1/trainees  statusCode: 200
#   state: completed  (duration ~10.7 ms, no failure)
#
# Page output after the fetch succeeded, verbatim:
#   HTTP 200 OK
#
#   {"data":[{"id":1,"joined":"2026-01-05T09:30:00","name":"Alice","score":92},{"id":2,"joined":"2026-01-06T10:00:00","name":"Bob","score":55},{"id":3,"joined":"2026-12-24T20:47:54.931624","name":"Grace","score":91},{"id":4,"joined":"2026-12-24T20:47:55.002632","name":"David","score":45},{"id":5,"joined":"2026-12-24T20:47:55.034599","name":"Eva","score":77}],"message":"5 of 5 trainees","page":1,"per_page":10,"status":"success","total":5}
#
# (Those five rows are the seeded Alice/Bob plus Grace/David/Eva left by the
# Assignment 2 server-restart proof; the output matches the database.)
#
# curl proof of the headers after the fix:
#
#   $ curl -s -D - -o NUL -H "Origin: http://127.0.0.1:5500" \
#          http://127.0.0.1:5055/api/v1/trainees
#   HTTP/1.1 200 OK
#   Content-Type: application/json
#   Content-Length: 438
#   Access-Control-Allow-Origin: http://127.0.0.1:5500        <- exact origin, not "*"
#
#   $ curl -s -D - -o NUL -H "Origin: http://evil.example" \
#          http://127.0.0.1:5055/api/v1/trainees
#   HTTP/1.1 200 OK
#   (no Access-Control-Allow-Origin header -> that origin is not allowed)
#
# Preflight for a JSON POST (Content-Type: application/json is not a CORS
# "simple" header, so the browser sends OPTIONS first):
#
#   $ curl -s -D - -o NUL -X OPTIONS \
#          -H "Origin: http://127.0.0.1:5500" \
#          -H "Access-Control-Request-Method: POST" \
#          -H "Access-Control-Request-Headers: content-type" \
#          http://127.0.0.1:5055/api/v1/trainees
#   HTTP/1.1 200 OK
#   Allow: POST, HEAD, OPTIONS, GET
#   Access-Control-Allow-Origin: http://127.0.0.1:5500
#   Access-Control-Allow-Headers: content-type
#   Access-Control-Max-Age: 600
#   Access-Control-Allow-Methods: DELETE, GET, OPTIONS, PATCH, POST, PUT
#
# Scope check - GET / is NOT under /api/*, so even with the allowed Origin it
# gets no Access-Control-Allow-Origin header:
#   $ curl -s -D - -o NUL -H "Origin: http://127.0.0.1:5500" http://127.0.0.1:5055/
#   HTTP/1.1 200 OK
#   Content-Type: application/json
#   (no Access-Control-Allow-Origin header)
#
# ---------------------------------------------------------------------------
# Task 3 - the exact allowed origin(s) and why each one needs access
# ---------------------------------------------------------------------------
# Allowed list (config.Config.CORS_ORIGINS):
#   ["http://127.0.0.1:5500"]      <- one origin, explicitly, never "*"
#
# Why this origin specifically needs access:
#   * http://127.0.0.1:5500 is where the static demo page cors_demo/index.html
#     is served from (python -m http.server 5500 --bind 127.0.0.1). That page
#     is a real browser client of the API: it calls fetch(API_URL) against
#     http://127.0.0.1:5055/api/v1/trainees to display the trainee list.
#   * Its scheme (http), host (127.0.0.1) and port (5500) differ from the
#     API's origin http://127.0.0.1:5055. Under the same-origin policy the
#     browser therefore refuses to expose the API response to this page
#     unless the API explicitly returns Access-Control-Allow-Origin:
#     http://127.0.0.1:5500. That exact string is what this origin match
#     sends, so the page can read the JSON (and can send JSON POST/PUT/PATCH
#     after a successful preflight).
#   * Note the host is 127.0.0.1, not localhost. localhost:5500 and
#     [::1]:5500 are different origins and are deliberately NOT allowed; the
#     demo page is opened at the 127.0.0.1:5500 address above.
#
# Why no other origin is allowed:
#   * There is no other browser frontend in this project - no React/Vite app,
#     no second static site. Everything else that calls the API is curl,
#     Python scripts or tests, and non-browser clients do not enforce CORS and
#     do not need an allow-list entry. Allowing origins "just in case" would
#     widen the browser attack surface for no client benefit.
#   * "*" would let ANY website opened in the same browser read responses from
#     /api/* (trainee names/scores, and later any authenticated data). Even
#     though this API has no cookies/auth yet, a wildcard is the wrong default
#     and becomes dangerous the moment authentication or browser credentials
#     are added. supports_credentials=False keeps browsers from sending
#     cookies cross-origin, and no Access-Control-Allow-Credentials header is
#     emitted.
#   * If a new frontend is added later (e.g. a dev server on another port), it
#     must be added to CORS_ORIGINS by its exact scheme://host:port - do not
#     replace the list with "*".
#
# Extra notes:
#   * CORS scoping is limited to /api/* (resources={r"/api/*": ...}), so the
#     "/" index route stays same-origin only.
#   * Only the methods the API actually exposes are allowed
#     (GET, POST, PUT, PATCH, DELETE, OPTIONS) and only the Content-Type
#     request header is allowed for JSON bodies.
#   * A block triggered by CORS is a browser-side rule, not access control:
#     curl and server-to-server callers can always reach the API regardless of
#     CORS (and can send any Origin header they like). Real protection for the
#     data still has to come from authentication/authorisation + HTTPS; CORS
#     only tells browsers which pages may read cross-origin responses.
#   * Regression check after adding Flask-CORS: errors_proof.py -> 15/15
#     match, config_proof.py and queries.py still pass; TestConfig inherits
#     CORS_ORIGINS = ["http://127.0.0.1:5500"].
# ===========================================================================
