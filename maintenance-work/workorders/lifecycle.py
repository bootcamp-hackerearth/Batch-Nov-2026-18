from dataclasses import dataclass
from datetime import datetime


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
    started_at: datetime | None
    completed_at: datetime | None
    closed_at: datetime | None