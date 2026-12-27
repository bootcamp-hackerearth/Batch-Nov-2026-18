"""SQLAlchemy model for the trainees table (Day 18 trainee resource).

Replaces the in-memory ``TRAINEES`` list that lived in api/routes/trainees.py.
Columns mirror the old Trainee dataclass fields exactly:
    id     INT AUTO_INCREMENT PRIMARY KEY
    name   VARCHAR(100) NOT NULL
    score  INT NOT NULL CHECK (0..100)
    joined DATETIME NOT NULL DEFAULT now
"""

from datetime import datetime

from api.extensions import db


class Trainee(db.Model):
    """One row of the trainees table."""

    __tablename__ = "trainees"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False)
    score = db.Column(db.Integer, nullable=False)
    joined = db.Column(db.DateTime, nullable=False, default=datetime.now)

    __table_args__ = (
        db.CheckConstraint("score BETWEEN 0 AND 100", name="trainees_score_check"),
    )

    def to_dict(self) -> dict:
        """JSON-safe output: datetime becomes an ISO 8601 string."""
        return {
            "id": self.id,
            "name": self.name,
            "score": self.score,
            "joined": self.joined.isoformat(),
        }

    def __repr__(self) -> str:
        return f"<Trainee id={self.id} name={self.name!r} score={self.score}>"
