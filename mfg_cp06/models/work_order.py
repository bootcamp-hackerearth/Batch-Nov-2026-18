from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Technician:
    """Represents a maintenance technician and availability details."""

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
    """Represents a corrective maintenance work order."""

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

    def confirm_lockout(self, lock_number: str) -> None:
        cleaned = lock_number.strip()
        if not cleaned:
            raise ValueError("lock_number must be non-empty")
        self.lock_number = cleaned
        self.lock_out_confirmed = True