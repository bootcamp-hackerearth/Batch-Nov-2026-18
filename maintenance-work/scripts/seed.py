from database import SessionLocal
from models import Asset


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

    try:
        for asset in assets:
            if db.get(Asset, asset.asset_id) is None:
                db.add(asset)

        db.commit()
        print("Asset seed data inserted successfully!")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_assets()