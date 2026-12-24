
from datetime import datetime

from app.extensions import db


class Trainee(db.Model):
    __tablename__ = "trainees"

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(100), nullable=False)

    email = db.Column(
        db.String(255),
        nullable=False,
        unique=True
    )

    score = db.Column(
        db.Integer,
        nullable=False,
        default=0
    )

    batch_id = db.Column(
        db.Integer,
        db.ForeignKey("batches.id"),
        nullable=False
    )

    joined = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    batch = db.relationship(
        "Batch",
        back_populates="trainees"
    )

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "score": self.score,
            "batch_id": self.batch_id,
            "joined": self.joined.isoformat()
        }
