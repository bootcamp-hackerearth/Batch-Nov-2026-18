
from database import SessionLocal
from models import Asset, Technician


def seed_assets():
    db = SessionLocal()

    assets = [
        Asset(
            asset_id="AST001",
            zone="Production",
            criticality="A",
            energy_types=["electrical"],
            cause_codes=["MOTOR_FAILURE"]
        ),
        Asset(
            asset_id="AST002",
            zone="Assembly",
            criticality="B",
            energy_types=["mechanical"],
            cause_codes=["BEARING_FAILURE"]
        ),
        Asset(
            asset_id="AST003",
            zone="Packaging",
            criticality="C",
            energy_types=["hydraulic"],
            cause_codes=["PRESSURE_FAILURE"]
        )
    ]

    technicians = [
        Technician(
            tech_id="TECH001",
            skills=["electrical"],
            zone="Production",
            shift="A",
            on_call=False
        ),
        Technician(
            tech_id="TECH002",
            skills=["mechanical"],
            zone="Assembly",
            shift="A",
            on_call=False
        ),
        Technician(
            tech_id="TECH003",
            skills=["electrical"],
            zone="Packaging",
            shift="B",
            on_call=True
        )
    ]

    try:
        for asset in assets:
            if db.get(Asset, asset.asset_id) is None:
                db.add(asset)

        for technician in technicians:
            if db.get(Technician, technician.tech_id) is None:
                db.add(technician)

        db.commit()
        print("Asset and technician seed data inserted successfully!")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_assets()
