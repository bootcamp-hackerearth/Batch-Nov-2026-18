def validate_lockout(asset, lock_out_confirmed, lock_number):
    energy_types = asset.energy_types or []

    required_types = ["electrical", "mechanical", "hydraulic"]

    for energy in energy_types:
        if energy.lower() in required_types:
            if not lock_out_confirmed or not lock_number:
                raise ValueError(
                    "Lock-out confirmation and lock number are required"
                )