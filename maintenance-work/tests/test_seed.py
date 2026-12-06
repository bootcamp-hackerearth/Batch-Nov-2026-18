import random

import storage
from models import Asset, Technician
from scripts.seed import (
    generate_assets,
    generate_parts,
    generate_technicians,
    seed_data,
    seed_json,
)


def test_generate_assets_is_a_generator():
    generator = generate_assets(random.Random(42))
    asset = next(generator)

    assert isinstance(asset, Asset)


def test_generate_assets_count_and_ids():
    assets = list(generate_assets(random.Random(42)))

    assert len(assets) == 40
    assert assets[0].asset_id == "A-001"
    assert assets[-1].asset_id == "A-040"


def test_generate_technicians_is_a_generator():
    generator = generate_technicians(random.Random(42))
    technician = next(generator)

    assert isinstance(technician, Technician)


def test_generate_technicians_count_and_ids():
    technicians = list(generate_technicians(random.Random(42)))

    assert len(technicians) == 12
    assert technicians[0].tech_id == "T-001"
    assert technicians[-1].tech_id == "T-012"


def test_generate_parts_count_and_range():
    parts = list(generate_parts(random.Random(42)))

    assert len(parts) == 10
    assert parts[0][0] == "PART-001"
    assert parts[-1][0] == "PART-010"
    assert all(3 <= qty <= 20 for _, qty in parts)


def test_seed_data_is_deterministic():
    first = seed_data(42)
    second = seed_data(42)

    assert first["assets"] == second["assets"]
    assert first["technicians"] == second["technicians"]
    assert first["stock"] == second["stock"]


def test_seed_json_creates_target_counts(tmp_path, monkeypatch):
    monkeypatch.setattr(
        storage,
        "DATA_FILE",
        tmp_path / "maintenance_data.json",
    )

    data = seed_json()

    assert len(data["assets"]) == 40
    assert len(data["technicians"]) == 12
    assert len(data["spare_stock"]) == 10


def test_seed_json_preserves_existing_records(tmp_path, monkeypatch):
    monkeypatch.setattr(
        storage,
        "DATA_FILE",
        tmp_path / "maintenance_data.json",
    )

    existing_asset = Asset(
        "CUSTOM-001",
        "Zone 1",
        "A",
        [],
        ["CAUSE-01"],
    )
    existing_technician = Technician(
        "CUSTOM-TECH",
        ["electrical"],
        "Zone 1",
        "A",
        False,
    )

    storage.save_data(
        [existing_asset],
        [],
        [],
        [existing_technician],
        [],
        [],
        spare_stock={"CUSTOM-PART": 5},
    )

    data = seed_json()

    assert existing_asset in data["assets"]
    assert existing_technician in data["technicians"]
    assert data["spare_stock"]["CUSTOM-PART"] == 5
    assert len(data["assets"]) == 40
    assert len(data["technicians"]) == 12


def test_seed_json_is_idempotent(tmp_path, monkeypatch):
    monkeypatch.setattr(
        storage,
        "DATA_FILE",
        tmp_path / "maintenance_data.json",
    )

    first = seed_json()
    second = seed_json()

    assert len(first["assets"]) == len(second["assets"]) == 40
    assert len(first["technicians"]) == len(second["technicians"]) == 12
    assert len({asset.asset_id for asset in second["assets"]}) == 40
    assert len(
        {technician.tech_id for technician in second["technicians"]}
    ) == 12
