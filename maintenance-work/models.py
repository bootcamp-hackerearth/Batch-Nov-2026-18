from dataclasses import dataclass, field
from datetime import datetime


class BaseRecord:
    """Shared base class demonstrating inheritance and super().__init__."""

    def __init__(self, record_label: str) -> None:
        self.record_label = record_label

    def summary(self) -> str:
        return self.record_label


@dataclass
class Asset:
    """Manufacturing machine or equipment with safety energy types and valid cause codes."""

    asset_id: str
    zone: str
    criticality: str  # A, B, or C
    energy_types: list[str] = field(default_factory=list)
    cause_codes: list[str] = field(default_factory=list)
    asset_class: str = 'general'

    def __str__(self) -> str:
        return f'Asset({self.asset_id}, zone={self.zone}, criticality={self.criticality})'


@dataclass
class BreakdownRequest:
    """Floor breakdown report raised by an operator (F-01)."""

    request_id: str
    asset_id: str
    reported_by: str
    symptom: str
    safety_impact: str
    production_impact: str
    priority: str
    created_at: datetime

    def __str__(self) -> str:
        return f'Request({self.request_id}, asset={self.asset_id}, priority={self.priority})'


@dataclass
class WorkOrder:
    """Corrective work order created for a breakdown request (F-03)."""

    wo_id: str
    request_id: str
    asset_id: str
    status: str = 'new'
    priority: str = 'P4'
    skill_required: str = 'mechanical'
    technician_id: str | None = None
    lock_out_confirmed: bool = False
    lock_number: str | None = None
    created_at: datetime | None = None
    due_by: datetime | None = None
    started_at: datetime | None = None
    completed_at: datetime | None = None
    closed_at: datetime | None = None
    action_taken: str | None = None
    parts_cost: float = 0.0
    supervisor_notified: bool = False

    def __str__(self) -> str:
        return f'WorkOrder({self.wo_id}, status={self.status}, priority={self.priority})'


@dataclass
class Technician:
    """Maintenance technician with certified skills, plant zone, and shift."""

    tech_id: str
    skills: list[str]
    zone: str
    shift: str  # A, B, or C
    on_call: bool = False
    absent: bool = False

    def __str__(self) -> str:
        return f'Technician({self.tech_id}, zone={self.zone}, shift={self.shift})'


@dataclass
class RepairRecord:
    """Repair summary required before a work order can close (F-06)."""

    wo_id: str
    cause_code: str
    action_taken: str
    downtime_min: int
    closed_by: str
    root_cause_text: str | None = None

    def __str__(self) -> str:
        return f'RepairRecord({self.wo_id}, cause={self.cause_code}, downtime={self.downtime_min}m)'


@dataclass
class PartIssue:
    """Spare part quantity issued to a work order (F-06)."""

    id: int
    wo_id: str
    part_no: str
    qty: int
    unit_cost: float


@dataclass
class SparePart:
    """Warehouse spare part stock item."""

    part_no: str
    stock_qty: int
    unit_cost: float
