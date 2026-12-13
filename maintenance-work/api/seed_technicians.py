from storage import load_data
from api.database import SessionLocal
from api.models import Technician

def seed_technicians():
    data = load_data()
    technicians = data[3]

    with SessionLocal() as session:
        for item in technicians:
            if not session.get(Technician, item.tech_id):
                session.add(Technician(
                    tech_id=item.tech_id,
                    skills=item.skills,
                    zone=item.zone,
                    shift=item.shift,
                    on_call=item.on_call
                ))

        session.commit()

    print(f"Loaded {len(technicians)} technicians into MySQL.")

if __name__ == "__main__":
    seed_technicians()