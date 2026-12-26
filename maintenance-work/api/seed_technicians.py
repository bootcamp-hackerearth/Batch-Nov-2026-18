import random

from api.database import SessionLocal
from api.models import Technician


def _skills_for(number):
    """Return skills ensuring every asset energy-type combination has coverage."""
    # Asset energy combinations:
    #   Motor/Conveyor/Compressor: electrical + mechanical
    #   Hydraulic Press: electrical + hydraulic
    #   Pump: electrical + mechanical + hydraulic
    if number in (1, 4, 5, 9):
        return ["electrical", "mechanical", "hydraulic"]
    if number in (2, 7, 10):
        return ["electrical", "mechanical"]
    if number in (3, 6, 8, 11):
        return ["electrical", "hydraulic"]
    return ["mechanical", "hydraulic"]


def seed_technicians():
    random.seed(42)

    zones = ["ZONE-1", "ZONE-2", "ZONE-3"]

    with SessionLocal() as session:
        for number in range(1, 13):
            tech_id = f"TECH{number:03d}"

            if session.get(Technician, tech_id):
                continue

            session.add(Technician(
                tech_id=tech_id,
                skills=_skills_for(number),
                zone=zones[(number - 1) % 3],
                shift=random.choice(["A", "B", "C"]),
                on_call=random.choice([True, False])
            ))

        session.commit()

    print("12 technicians seeded successfully.")


if __name__ == "__main__":
    seed_technicians()
