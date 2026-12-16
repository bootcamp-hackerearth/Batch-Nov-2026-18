import random

from api.database import SessionLocal
from api.models import Technician


def seed_technicians():
    random.seed(42)

    skills = ["electrical", "mechanical", "hydraulic", "instrumentation"]
    zones = ["ZONE-1", "ZONE-2", "ZONE-3"]

    with SessionLocal() as session:
        for number in range(1, 13):
            tech_id = f"TECH{number:03d}"

            if session.get(Technician, tech_id):
                continue

            session.add(Technician(
                tech_id=tech_id,
                skills=random.sample(skills, 2),
                zone=zones[(number - 1) % 3],
                shift=random.choice(["A", "B", "C"]),
                on_call=random.choice([True, False])
            ))

        session.commit()

    print("12 technicians seeded successfully.")


if __name__ == "__main__":
    seed_technicians()