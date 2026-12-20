"""Entry point for Day 24 ORM-wired Trainee API."""

from api import create_app
from extensions import db

app = create_app()

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
