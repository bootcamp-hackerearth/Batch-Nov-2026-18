
from app.extensions import db


class Batch(db.Model):
    __tablename__ = "batches"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    started_on = db.Column(db.Date, nullable=False)

    trainees = db.relationship(
        "Trainee",
        back_populates="batch"
    )

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "started_on": self.started_on.isoformat()
        }
