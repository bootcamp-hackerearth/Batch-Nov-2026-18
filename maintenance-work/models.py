from dataclasses import dataclass
from datetime import datetime, timezone

from exceptions import ValidationError

VALID_CRITICALITIES = {"A", "B", "C"}
VALID_ENERGY_TYPES = {"electrical", "mechanical", "hydraulic"}
VALID_PRIORITIES = {"P1", "P2", "P3", "P4"}
VALID_WORK_ORDER_STATUSES = {
    "new",
    "assigned",
    "in_progress",
    "waiting_parts",
    "completed",
    "closed",
}
VALID_SHIFTS = {"A", "B", "C"}


@dataclass
class Asset:
    asset_id: str
    zone: str
    criticality: str
    energy_types: list[str]
    cause_codes: list[str]

    def __post_init__(self):
        if self.criticality not in VALID_CRITICALITIES:
            raise ValidationError("criticality must be A, B or C")
        if any(
            energy_type not in VALID_ENERGY_TYPES
            for energy_type in self.energy_types
        ):
            raise ValidationError(
                "energy_types must be electrical, mechanical or hydraulic"
            )

    def requires_lockout(self):
        return bool(self.energy_types)


@dataclass
class BreakdownRequest:
    asset_id: str
    reported_by: str
    symptom: str
    safety_impact: str
    production_impact: str
    priority: str
    request_id: str
    created_at: datetime | None = None

    def __post_init__(self):
        if len(self.symptom) > 500:
            raise ValidationError("symptom must be 500 characters or fewer")
        if self.priority not in VALID_PRIORITIES:
            raise ValidationError("priority must be P1, P2, P3 or P4")
        if self.created_at is None:
            self.created_at = datetime.now(timezone.utc)


@dataclass
class WorkOrder:
    wo_id: str
    request_id: str
    asset_id: str
    status: str
    skill_required: str
    technician_id: str | None
    lock_out_confirmed: bool
    lock_number: str | None
    due_by: datetime
    started_at: datetime | None = None
    completed_at: datetime | None = None
    closed_at: datetime | None = None
    parts_cost: float = 0.0

    def __post_init__(self):
        if self.status not in VALID_WORK_ORDER_STATUSES:
            raise ValidationError("Given status is not a valid work order status")

    def is_open(self):
        return self.status != "closed"

    def is_closed(self):
        return self.status == "closed"


@dataclass
class Technician:
    tech_id: str
    skills: list[str]
    zone: str
    shift: str
    on_call: bool
    absent: bool = False

    def __post_init__(self):
        if self.shift not in VALID_SHIFTS:
            raise ValidationError("shift must be A, B or C")

    def can_handle(self, skill, shift, zone):
        return (
            not self.absent
            and skill in self.skills
            and self.shift == shift
            and self.zone == zone
        )


@dataclass
class RepairRecord:
    wo_id: str
    cause_code: str
    action_taken: str
    downtime_min: int
    root_cause_text: str | None
    closed_by: str

    def __post_init__(self):
        if (
            not isinstance(self.downtime_min, int)
            or isinstance(self.downtime_min, bool)
            or self.downtime_min < 0
        ):
            raise ValidationError("downtime_min must be a whole number, 0 or more")


@dataclass
class PartIssue:
    id: int
    wo_id: str
    part_no: str
    qty: int
    unit_cost: float

    def total_cost(self):
        return self.qty * self.unit_cost
