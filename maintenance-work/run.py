"""Flask entry point for MFG-CP-06 Sprint 2 REST API."""

from api import create_app

app = create_app()

if __name__ == '__main__':
    app.run(debug=True)

