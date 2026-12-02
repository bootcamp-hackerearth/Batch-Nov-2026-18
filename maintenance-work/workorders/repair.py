from dataclasses import dataclass


@dataclass
class RepairRecord:
    wo_id: str
    cause_code: str
    action_taken: str
    downtime_min: int
    root_cause_text: str | None
    closed_by: str