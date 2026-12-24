from datetime import date

from app import create_app
from app.extensions import db
from app.models import Batch

app = create_app()

with app.app_context():
    batch = db.session.execute(
        db.select(Batch).where(Batch.name == "Python Full Stack")
    ).scalar_one_or_none()

    if batch is None:
        batch = Batch(
            name="Python Full Stack",
            started_on=date(2026, 12, 18)
        )

        db.session.add(batch)
        db.session.commit()

        print("Sample batch created successfully!")
    else:
        print("Sample batch already exists.")

    print(batch.to_dict())