from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class Asset:
    asset_id: str
    zone: str
    criticality: str
    energy_types: list[str]
    cause_codes: list[str]
    asset_class: str = "press"


@dataclass
class Technician:
    tech_id: str
    skills: list[str]
    zone: str
    shift: str
    on_call: bool = False
    absent: bool = False


@dataclass
class BreakdownRequest:
    request_id: str
    asset_id: str
    reported_by: str
    symptom: str
    safety_impact: str
    production_impact: str
    priority: str
    created_at: datetime


@dataclass
class WorkOrder:
    wo_id: str
    request_id: str
    asset_id: str
    status: str = "new"
    priority: str = "P3"
    skill_required: str = "mechanical"
    technician_id: Optional[str] = None
    created_at: Optional[datetime] = None
    due_by: Optional[datetime] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    closed_at: Optional[datetime] = None
    lock_out_confirmed: bool = False
    lock_number: Optional[str] = None
    supervisor_notified: bool = False
    sla_alerts_sent: set[str] = field(default_factory=set)
    parts_cost: float = 0.0
    action_taken: Optional[str] = None


@dataclass
class RepairRecord:
    wo_id: str
    cause_code: str
    action_taken: str
    downtime_min: int
    closed_by: str = "SYSTEM"
    root_cause_text: Optional[str] = None


@dataclass
class Part:
    part_no: str
    stock_qty: int
    unit_cost: float
    name: str = "Spare Part"


SparePart = Part


@dataclass
class PartIssue:
    id: str
    wo_id: str
    part_no: str
    qty: int
    unit_cost: float