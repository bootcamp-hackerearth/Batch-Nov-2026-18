from api.database import SessionLocal
from api.models import Asset

# Each zone has a mix of A, B and C criticality assets.
ASSET_TYPES = [
    ("Motor", ["electrical", "mechanical"], ["bearing_failure", "motor_overheating", "electrical_fault"]),
    ("Pump", ["electrical", "mechanical", "hydraulic"], ["seal_leakage", "bearing_failure", "pressure_loss"]),
    ("Hydraulic Press", ["electrical", "hydraulic"], ["pressure_loss", "oil_leakage", "hydraulic_fault"]),
    ("Conveyor", ["electrical", "mechanical"], ["belt_failure", "motor_overheating", "bearing_failure"]),
    ("Compressor", ["electrical", "mechanical"], ["pressure_loss", "overheating", "valve_failure"]),
]


def seed_assets():
    with SessionLocal() as session:
        for number in range(1, 41):
            asset_id = f"ASSET{number:03d}"
            if session.get(Asset, asset_id):
                continue
            zone_number = ((number - 1) % 3) + 1
            criticality = ["A", "B", "C"][((number - 1) // 3) % 3]
            asset_type, energy, causes = ASSET_TYPES[(number - 1) % len(ASSET_TYPES)]
            session.add(Asset(
                asset_id=asset_id,
                zone=f"ZONE-{zone_number}",
                criticality=criticality,
                asset_class=asset_type,
                energy_types=energy,
                cause_codes=causes,
            ))
        session.commit()
    print("40 assets seeded across 3 zones and all criticality levels.")


if __name__ == "__main__":
    seed_assets()
