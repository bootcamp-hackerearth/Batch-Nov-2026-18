from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone


@dataclass
class Asset:
    asset_id: str
    zone: str
    criticality: str
    energy_types: list[str] = field(default_factory=list)
    cause_codes: list[str] = field(default_factory=list)

    def supports_cause(self, cause_code: str) -> bool:
        return cause_code.strip() in self.cause_codes

    def requires_lockout(self) -> bool:
        hazardous = {"electrical", "mechanical", "hydraulic"}
        return any(e.strip().lower() in hazardous for e in self.energy_types)


@dataclass
class BreakdownRequest:
    request_id: str
    asset_id: str
    reported_by: str
    symptom: str
    safety_impact: str = "none"
    production_impact: str = "none"
    priority: str = "P4"
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def __post_init__(self) -> None:
        self.symptom = self.symptom.strip()
        if len(self.symptom) > 500:
            raise ValueError("symptom cannot exceed 500 characters")


@dataclass
class Technician:
    tech_id: str
    skills: list[str] = field(default_factory=list)
    zone: str = ""
    shift: str = ""
    on_call: bool = False

    def has_skill(self, skill_required: str) -> bool:
        target = skill_required.strip().lower()
        return any(s.strip().lower() == target for s in self.skills)


@dataclass
class WorkOrder:
    wo_id: str
    request_id: str
    asset_id: str
    status: str = "new"
    skill_required: str = ""
    technician_id: str | None = None
    lock_out_confirmed: bool = False
    lock_number: str | None = None
    due_by: datetime | None = None
    started_at: datetime | None = None
    completed_at: datetime | None = None
    closed_at: datetime | None = None


@dataclass
class RepairRecord:
    wo_id: str
    cause_code: str
    action_taken: str
    downtime_min: int
    root_cause_text: str | None = None
    closed_by: str = ""

    def __post_init__(self) -> None:
        self.cause_code = self.cause_code.strip()
        self.action_taken = self.action_taken.strip()
        if not isinstance(self.downtime_min, int) or isinstance(self.downtime_min, bool) or self.downtime_min < 0:
            raise ValueError("downtime_min must be an integer >= 0")


@dataclass
class PartIssue:
    id: str
    wo_id: str
    part_no: str
    qty: int
    unit_cost: float

    def __post_init__(self) -> None:
        if self.qty <= 0:
            raise ValueError("qty must be greater than 0")
        if self.unit_cost < 0:
            raise ValueError("unit_cost cannot be negative")

    @property
    def total_cost(self) -> float:
        return round(self.qty * self.unit_cost, 2)
