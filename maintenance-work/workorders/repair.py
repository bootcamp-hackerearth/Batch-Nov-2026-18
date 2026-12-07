from dataclasses import dataclass


@dataclass(frozen=True)
class RepairRecord:
    wo_id: str
    cause_code: str
    action_taken: str
    downtime_min: int
    root_cause_text: str | None
    closed_by: str


def validate_repair_record(
    repair_record: RepairRecord,
    asset_cause_codes: list[str],
    priority: str
) -> None:

    if repair_record.cause_code not in asset_cause_codes:
        raise ValueError("Invalid cause code for this asset")

    if not repair_record.action_taken.strip():
        raise ValueError("Action taken is required")

    if type(repair_record.downtime_min) is not int:
        raise ValueError("Downtime must be an integer")

    if repair_record.downtime_min < 0:
        raise ValueError("Downtime cannot be negative")

    if priority in ["P1", "P2"]:
        if (
            repair_record.root_cause_text is None
            or not repair_record.root_cause_text.strip()
        ):
            raise ValueError("Root cause is required for P1 and P2")

def close_work_order(
    work_order,
    repair_records,
    asset_cause_codes,
    priority,
    cause_code,
    action_taken,
    downtime_min,
    root_cause_text,
    closed_by,
):
    """Create and validate a repair record, then close its work order."""
    repair_record = RepairRecord(
        wo_id=work_order.wo_id,
        cause_code=cause_code,
        action_taken=action_taken,
        downtime_min=downtime_min,
        root_cause_text=root_cause_text or None,
        closed_by=closed_by,
    )
    work_order.close(repair_record, asset_cause_codes, priority)
    repair_records.append(repair_record)
    return repair_record
