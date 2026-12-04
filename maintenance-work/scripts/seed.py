from __future__ import annotations

from pathlib import Path
import random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _loader import load_mod

models_mod = load_mod("models.py", "mw_models")
Asset, Technician = models_mod.Asset, models_mod.Technician

ZONES = ["Zone-A", "Zone-B", "Zone-C", "Zone-D"]
CRITICALITIES = ["low", "medium", "high", "critical"]
ENERGY_POOL = ["electrical", "mechanical", "hydraulic", "pneumatic"]
CAUSE_POOL = ["BRG_WEAR", "OVERHEAT", "LEAK_HYD", "SENSOR_FLT", "BELT_SLIP"]
SKILLS = ["electrical", "mechanical", "hydraulic", "instrumentation"]
SHIFTS = ["Day", "Swing", "Night"]


def generate_seed_data(seed: int = 42) -> tuple[list[Asset], list[Technician]]:
    rng = random.Random(seed)
    assets: list[Asset] = []
    for idx in range(1, 41):
        assets.append(
            Asset(
                asset_id=f"AST-{idx:03d}",
                zone=ZONES[(idx - 1) % len(ZONES)],
                criticality=CRITICALITIES[(idx - 1) % len(CRITICALITIES)],
                energy_types=[rng.choice(ENERGY_POOL)],
                cause_codes=rng.sample(CAUSE_POOL, k=2),
            )
        )
    technicians: list[Technician] = []
    for idx in range(1, 13):
        technicians.append(
            Technician(
                tech_id=f"TECH-{idx:02d}",
                skills=[SKILLS[(idx - 1) % len(SKILLS)], SKILLS[idx % len(SKILLS)]],
                zone=ZONES[(idx - 1) % len(ZONES)],
                shift=SHIFTS[(idx - 1) % len(SHIFTS)],
                on_call=(idx % 4 == 0),
            )
        )
    return assets, technicians


if __name__ == "__main__":
    seed_assets, seed_techs = generate_seed_data(42)
    print(f"Seeded {len(seed_assets)} assets and {len(seed_techs)} technicians (seed=42).")
