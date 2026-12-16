"""Entry point for library_api (S2-T26 / S2-T29)."""

from app import create_app

app = create_app()

if __name__ == '__main__':
    app.run(debug=True)
