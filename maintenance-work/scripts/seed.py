from database import SessionLocal
from models import Asset, Technician, SpareStock


def seed_assets():
    db = SessionLocal()

    assets = [
        Asset(
            asset_id="AST001",
            zone="Zone-1",
            criticality="A",
            energy_types=["electrical"],
            cause_codes=["MOTOR_FAILURE"],
            asset_class="Motor"
        ),
        Asset(
            asset_id="AST002",
            zone="Zone-2",
            criticality="B",
            energy_types=["mechanical"],
            cause_codes=["BEARING_FAILURE"],
            asset_class="Motor"
        ),
        Asset(
            asset_id="AST003",
            zone="Zone-3",
            criticality="C",
            energy_types=["hydraulic"],
            cause_codes=["PRESSURE_FAILURE"],
            asset_class="Motor"
        )
    ]

    technicians = [
        Technician(
            tech_id="TECH001",
            skills=["electrical"],
            zone="Zone-1",
            shift="A",
            on_call=False
        ),
        Technician(
            tech_id="TECH002",
            skills=["mechanical"],
            zone="Zone-2",
            shift="A",
            on_call=False
        ),
        Technician(
            tech_id="TECH003",
            skills=["electrical"],
            zone="Zone-3",
            shift="B",
            on_call=True
        )
    ]

    spare_parts = [
        SpareStock(
            part_no="PART001",
            stock_qty=100,
            unit_cost=250.00
        ),
        SpareStock(
            part_no="PART002",
            stock_qty=50,
            unit_cost=500.00
        ),
        SpareStock(
            part_no="PART003",
            stock_qty=75,
            unit_cost=150.00
        )
    ]

    try:
        # Insert or update assets
        for asset in assets:
            existing = db.get(Asset, asset.asset_id)

            if existing is None:
                db.add(asset)
            else:
                existing.zone = asset.zone
                existing.asset_class = asset.asset_class

        # Insert or update technicians
        for technician in technicians:
            existing = db.get(Technician, technician.tech_id)

            if existing is None:
                db.add(technician)
            else:
                existing.zone = technician.zone

        # Insert spare parts
        for spare in spare_parts:
            existing = db.get(SpareStock, spare.part_no)

            if existing is None:
                db.add(spare)

        db.commit()

        print("Asset, technician and spare stock seed data saved successfully!")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_assets()