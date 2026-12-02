from dataclasses import dataclass


@dataclass
class PartIssue:
    id: int
    wo_id: str
    part_no: str
    qty: int
    unit_cost: float