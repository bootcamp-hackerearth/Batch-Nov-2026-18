from datetime import datetime, timezone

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


class Asset:
    def __init__(
        self,
        asset_id: str,
        zone: str,
        criticality: str,
        energy_types: list[str],
        cause_codes: list[str],
    ):
        if criticality not in VALID_CRITICALITIES:
            raise ValueError("criticality must be A, B or C")
        if any(energy_type not in VALID_ENERGY_TYPES for energy_type in energy_types):
            raise ValueError("energy_types must be electrical, mechanical or hydraulic")

        self.asset_id = asset_id
        self.zone = zone
        self.criticality = criticality
        self.energy_types = energy_types
        self.cause_codes = cause_codes


class BreakdownRequest:
    def __init__(
        self,
        asset_id: str,
        reported_by: str,
        symptom: str,
        safety_impact: str,
        production_impact: str,
        priority: str,
        request_id: str,
        created_at: datetime | None = None,
    ):
        if len(symptom) > 500:
            raise ValueError("symptom must be 500 characters or fewer")
        if priority not in VALID_PRIORITIES:
            raise ValueError("priority must be P1, P2, P3 or P4")

        self.request_id = request_id
        self.asset_id = asset_id
        self.reported_by = reported_by
        self.symptom = symptom
        self.safety_impact = safety_impact
        self.production_impact = production_impact
        self.priority = priority
        self.created_at = created_at or datetime.now(timezone.utc)


class WorkOrder:
    def __init__(
        self,
        wo_id: str,
        request_id: str,
        asset_id: str,
        status: str,
        skill_required: str,
        technician_id: str | None,
        lock_out_confirmed: bool,
        lock_number: str | None,
        due_by: datetime,
        started_at: datetime | None = None,
        completed_at: datetime | None = None,
        closed_at: datetime | None = None,
    ):
        if status not in VALID_WORK_ORDER_STATUSES:
            raise ValueError("Given status is not a valid work order status")

        self.wo_id = wo_id
        self.request_id = request_id
        self.asset_id = asset_id
        self.status = status
        self.skill_required = skill_required
        self.technician_id = technician_id
        self.lock_out_confirmed = lock_out_confirmed
        self.lock_number = lock_number
        self.due_by = due_by
        self.started_at = started_at
        self.completed_at = completed_at
        self.closed_at = closed_at


class Technician:
    def __init__(
        self,
        tech_id: str,
        skills: list[str],
        zone: str,
        shift: str,
        on_call: bool,
    ):
        if shift not in VALID_SHIFTS:
            raise ValueError("shift must be A, B or C")

        self.tech_id = tech_id
        self.skills = skills
        self.zone = zone
        self.shift = shift
        self.on_call = on_call


class RepairRecord:
    def __init__(
        self,
        wo_id: str,
        cause_code: str,
        action_taken: str,
        downtime_min: int,
        root_cause_text: str | None,
        closed_by: str,
    ):
        if (
            not isinstance(downtime_min, int)
            or isinstance(downtime_min, bool)
            or downtime_min < 0
        ):
            raise ValueError("downtime_min must be a whole number, 0 or more")

        self.wo_id = wo_id
        self.cause_code = cause_code
        self.action_taken = action_taken
        self.downtime_min = downtime_min
        self.root_cause_text = root_cause_text
        self.closed_by = closed_by


class PartIssue:
    def __init__(
        self,
        id: int,
        wo_id: str,
        part_no: str,
        qty: int,
        unit_cost: float,
    ):
        self.id = id
        self.wo_id = wo_id
        self.part_no = part_no
        self.qty = qty
        self.unit_cost = unit_cost
