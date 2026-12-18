
def validate_lockout(asset, lock_out_confirmed, lock_number):
    # Energy assets require lock-out confirmation.
    if asset.energy_types:
        if not lock_out_confirmed or not lock_number:
            raise ValueError(
                "Lock-out confirmation and lock number are required"
            )
