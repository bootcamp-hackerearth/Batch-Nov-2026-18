"""Create the database tables and seed the two Day 18 trainees.

Run from Day_17_18_23_24:
    python init_db.py

Uses the normal app config (DevelopmentConfig -> SQLALCHEMY_DATABASE_URI from
.env, i.e. instance/library_practice.db). Safe to re-run:
  * db.create_all() only creates tables that are missing
  * the seed rows are inserted only when the trainees table is empty
"""

from datetime import datetime

from api import create_app
from api.extensions import db
from api.models import Trainee

app = create_app()

with app.app_context():
    db.create_all()

    if db.session.scalar(db.select(db.func.count(Trainee.id))) == 0:
        db.session.add_all(
            [
                Trainee(name="Alice", score=92, joined=datetime(2026, 1, 5, 9, 30)),
                Trainee(name="Bob", score=55, joined=datetime(2026, 1, 6, 10, 0)),
            ]
        )
        db.session.commit()
        print("Seeded Alice (id 1, score 92) and Bob (id 2, score 55).")
    else:
        print("trainees table already has rows - seed skipped.")

    rows = db.session.scalars(db.select(Trainee).order_by(Trainee.id)).all()
    print(f"Tables: {sorted(db.metadata.tables)}")
    print("Trainees in database:")
    for trainee in rows:
        print(f"  {trainee!r} joined={trainee.joined.isoformat()}")
