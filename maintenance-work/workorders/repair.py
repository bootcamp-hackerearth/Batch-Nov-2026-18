
from intake.asset import Asset


class RepairRecordError(Exception):
    pass


class RepairRecord:
    def __init__(
        self,
        wo_id,
        cause_code,
        action_taken,
        downtime_min,
        root_cause_text,
        closed_by,
        asset_id=None,
        created_at=None
    ):
        self.wo_id = wo_id
        self.cause_code = cause_code
        self.action_taken = action_taken
        self.downtime_min = downtime_min
        self.root_cause_text = root_cause_text
        self.closed_by = closed_by
        self.asset_id = asset_id
        self.created_at = created_at

    def __str__(self):
        return (
            f"Work Order: {self.wo_id}, "
            f"Cause: {self.cause_code}, "
            f"Downtime: {self.downtime_min} minutes"
        )

    def __repr__(self):
        return (
            f"RepairRecord(wo_id={self.wo_id!r}, "
            f"cause_code={self.cause_code!r}, "
            f"downtime_min={self.downtime_min!r})"
        )


def validate_repair_record(
    repair_record: RepairRecord,
    asset: Asset
) -> bool:

    if repair_record.cause_code not in asset.cause_codes:
        raise RepairRecordError("Invalid cause code")

    if not repair_record.action_taken:
        raise RepairRecordError("Action taken is required")

    if (
        not isinstance(repair_record.downtime_min, int)
        or isinstance(repair_record.downtime_min, bool)
    ):
        raise RepairRecordError("Downtime must be a whole number")

    if repair_record.downtime_min < 0:
        raise RepairRecordError("Downtime cannot be negative")

    return True


asset_id=None,
created_at=None