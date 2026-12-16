from api.database import SessionLocal
from api.models import SpareStock


def seed_spare_stock():
    with SessionLocal() as session:
        for number in range(1, 11):
            part_no = f"PART-{number:03d}"

            if session.get(SpareStock, part_no):
                continue

            session.add(SpareStock(
                part_no=part_no,
                quantity=15
            ))

        session.commit()

    print("10 spare parts seeded successfully.")


if __name__ == "__main__":
    seed_spare_stock()