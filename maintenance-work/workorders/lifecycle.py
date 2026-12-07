from dataclasses import dataclass
from datetime import datetime
from functools import wraps

from .repair import RepairRecord, validate_repair_record


def require_status(expected_status: str, error_message: str):
    """Check a work order status before running a lifecycle method."""
    def decorator(method):
        @wraps(method)
        def wrapper(self, *args, **kwargs):
            if self.status != expected_status:
                raise ValueError(error_message)
            return method(self, *args, **kwargs)

        return wrapper

    return decorator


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

    @require_status("new", "Work order must be new to assign")
    def assign(self, technician_id: str) -> None:
        if not technician_id or not technician_id.strip():
            raise ValueError("Technician ID is required")

        self.technician_id = technician_id.strip()
        self.status = "assigned"

    @require_status("assigned", "Work order must be assigned to start")
    def start(self, energy_types: list[str]) -> None:
        required_energy_types = [
            "electrical",
            "mechanical",
            "hydraulic"
        ]

        for energy in energy_types:
            if energy.lower() in required_energy_types:
                if not self.lock_out_confirmed or not self.lock_number:
                    raise ValueError("Lock-out confirmation is required")
                break

        self.status = "in_progress"
        self.started_at = datetime.now()

    @require_status("in_progress", "Work order must be in progress")
    def request_parts(self) -> None:
        self.status = "waiting_parts"

    @require_status("waiting_parts", "Work order must be waiting for parts")
    def resume(self) -> None:
        self.status = "in_progress"

    @require_status("in_progress", "Work order must be in progress to complete")
    def complete(self) -> None:
        self.status = "completed"
        self.completed_at = datetime.now()

    @require_status("completed", "Work order must be completed to close")
    def close(
        self,
        repair_record: RepairRecord | None,
        asset_cause_codes: list[str],
        priority: str
    ) -> None:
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

def start_work_order(work_order: WorkOrder, energy_types: list[str]) -> None:
    """Start an assigned work order after checking required lock-out."""
    work_order.start(energy_types)


def resume_work_order(work_order: WorkOrder) -> None:
    """Resume a work order after parts are received."""
    work_order.resume()


def complete_work_order(work_order: WorkOrder) -> None:
    """Mark an in-progress work order as completed."""
    work_order.complete()


def get_recent_work_orders(work_orders):
    """Return non-demo work orders that are still open."""
    return [
        item for item in work_orders
        if not item.wo_id.upper().startswith("DEMO-WO-")
        and item.status.lower() not in {"completed", "closed"}
    ]


def get_work_order_history(work_orders):
    """Return demo and completed/closed work orders."""
    return [
        item for item in work_orders
        if (
            item.wo_id.upper().startswith("DEMO-WO-")
            or item.status.lower() in {"completed", "closed"}
        )
    ]


def find_asset_for_work_order(work_order: WorkOrder, assets):
    """Find the asset linked to a work order."""
    return next(
        (asset for asset in assets
         if asset.asset_id.upper() == work_order.asset_id.upper()),
        None,
    )


def get_startable_work_orders(work_orders, assets):
    """Return assigned work orders whose required lock-out is confirmed."""
    lockout_energy_types = {"electrical", "mechanical", "hydraulic"}
    available = []

    for work_order in work_orders:
        if work_order.status.lower() != "assigned":
            continue
        asset = find_asset_for_work_order(work_order, assets)
        if asset is None:
            continue
        requires_lockout = bool(set(asset.energy_types) & lockout_energy_types)
        if not requires_lockout or work_order.lock_out_confirmed:
            available.append(work_order)

    return available
