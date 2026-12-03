from dataclasses import dataclass
from datetime import datetime
from .repair import validate_repair_record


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

    def assign(self, technician_id):
        if self.status != "new":
            raise ValueError("Work order must be new to assign")

        self.technician_id = technician_id
        self.status = "assigned"

    def start(self, energy_types):

        if self.status != "assigned":
            raise ValueError("Work order must be assigned to start")

        required_energy_types = [
            "electrical",
            "mechanical",
            "hydraulic"
        ]

        if any(energy in required_energy_types for energy in energy_types):

            if not self.lock_out_confirmed or not self.lock_number:
                raise ValueError("Lock-out confirmation is required")

        self.status = "in_progress"
        self.started_at = datetime.now()

    def request_parts(self):
        if self.status != "in_progress":
            raise ValueError("Work order must be in progress")

        self.status = "waiting_parts"

    def resume(self):
        if self.status != "waiting_parts":
            raise ValueError("Work order must be waiting for parts")

        self.status = "in_progress"

    def complete(self):
        if self.status != "in_progress":
            raise ValueError("Work order must be in progress to complete")

        self.status = "completed"
        self.completed_at = datetime.now()

    def close(self, repair_record, asset_cause_codes, priority):
        if self.status != "completed":
            raise ValueError("Work order must be completed to close")

        if repair_record is None:
            raise ValueError("Repair record is required to close")

        if repair_record.wo_id != self.wo_id:
            raise ValueError("Repair record does not match work order")

        validate_repair_record(
            repair_record,
            asset_cause_codes,
            priority
        )

        self.status = "closed"
        self.closed_at = datetime.now()