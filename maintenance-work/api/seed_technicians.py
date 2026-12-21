from .database import db
from .models import Technician

SHIFTS = ["A", "B", "C"]
ZONES = ["Z1", "Z2", "Z3"]
SKILL_SETS = [
    ["hydraulic", "mechanical"],
    ["mechanical"],
    ["electrical"],
    ["hydraulic", "electrical"],
]


def build_technicians(count: int = 12) -> list[dict]:
  techs = [{
      "tech_id": "TECH-HYD-01",
      "skills": ["hydraulic", "mechanical"],
      "zone": "Z1",
      "shift": "A",
      "on_call": False,
  }]
  for idx in range(2, count + 1):
    techs.append({
        "tech_id": f"TECH-{idx:03d}",
        "skills": SKILL_SETS[(idx - 2) % len(SKILL_SETS)],
        "zone": ZONES[(idx - 2) % len(ZONES)],
        "shift": SHIFTS[(idx - 2) % len(SHIFTS)],
        "on_call": idx % 3 == 0,
    })
  return techs


def seed_technicians(count: int = 12) -> int:
  rows = build_technicians(count)
  for data in rows:
    existing = db.session.get(Technician, data["tech_id"])
    if existing:
      for k, v in data.items():
        setattr(existing, k, v)
    else:
      db.session.add(Technician(**data))
  db.session.commit()
  return len(rows)