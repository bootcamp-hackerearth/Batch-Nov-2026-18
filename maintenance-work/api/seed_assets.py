from .database import db
from .models import Asset

ASSET_CLASSES = ["hydraulic", "mechanical", "electrical"]
ZONES = ["Z1", "Z2", "Z3"]
CRITICALITIES = ["A", "B", "C"]
CAUSE_POOL = {
    "hydraulic": ["SEAL_LEAK", "VALVE_FAULT", "PRESSURE_DROP"],
    "mechanical": ["BEARING_WEAR", "MISALIGNMENT", "BELT_SLIP"],
    "electrical": ["DRIVE_TRIP", "SENSOR_FAULT", "OVERHEAT"],
}


def build_assets(count: int = 40) -> list[dict]:
  assets = [{
      "asset_id": "AST-PM-01",
      "name": "Hydraulic Press 1",
      "asset_class": "hydraulic",
      "zone": "Z1",
      "criticality": "A",
      "energy_types": ["hydraulic"],
      "cause_codes": CAUSE_POOL["hydraulic"],
  }]
  for idx in range(2, count + 1):
    asset_class = ASSET_CLASSES[(idx - 2) % len(ASSET_CLASSES)]
    assets.append({
        "asset_id": f"AST-{idx:03d}",
        "name": f"{asset_class.title()} Unit {idx:02d}",
        "asset_class": asset_class,
        "zone": ZONES[(idx - 2) % len(ZONES)],
        "criticality": CRITICALITIES[(idx - 2) % len(CRITICALITIES)],
        "energy_types": [] if idx % 7 == 0 else [asset_class],
        "cause_codes": CAUSE_POOL[asset_class],
    })
  return assets


def seed_assets(count: int = 40) -> int:
  rows = build_assets(count)
  for data in rows:
    existing = db.session.get(Asset, data["asset_id"])
    if existing:
      for k, v in data.items():
        setattr(existing, k, v)
    else:
      db.session.add(Asset(**data))
  db.session.commit()
  return len(rows)