from dataclasses import dataclass
from datetime import datetime

from config import (
    P1_RESPONSE_MIN,
    P2_RESPONSE_HOURS,
    P3_RESPONSE_HOURS,
    P4_RESPONSE_WORKDAYS,
)
from intake.priority import calculate_priority, calculate_due_by
from workorders.lifecycle import WorkOrder


@dataclass
class Assets:
    asset_id: str
    zone: str
    criticality: str
    energy_types: list[str]
    cause_codes: list[str]


@dataclass
class Requests:
    request_id: str
    asset_id: str
    reported_by: str
    symptom: str
    safety_impact: str
    production_impact: str
    priority: str
    created_at: datetime

    def __post_init__(self):
        if len(self.symptom) > 500:
            raise ValueError("Symptom cannot exceed 500 characters")

        if self.safety_impact not in ["none", "minor", "major"]:
            raise ValueError("Invalid safety impact")

        if self.production_impact not in ["none", "partial", "line_down"]:
            raise ValueError("Invalid production impact")


def create_breakdown_records(
    assets: list[Assets],
    requests: list[Requests],
    work_orders: list[WorkOrder],
    asset_id: str,
    zone: str,
    criticality: str,
    energy_types: list[str],
    cause_codes: list[str],
    skill_required: str,
    reported_by: str,
    symptom: str,
    safety_impact: str,
    production_impact: str,
) -> tuple[Assets, Requests, WorkOrder]:

    # Create Asset
    asset = Assets(
        asset_id=asset_id,
        zone=zone,
        criticality=criticality,
        energy_types=energy_types,
        cause_codes=cause_codes,
    )

    # Calculate priority
    priority = calculate_priority(
        safety_impact,
        production_impact,
        asset.criticality,
    )

    # Calculate response deadline
    created_at = datetime.now()
    due_by = calculate_due_by(priority, created_at)

    # Create Breakdown Request
    request = Requests(
        request_id=f"REQ{len(requests) + 1:03}",
        asset_id=asset.asset_id,
        reported_by=reported_by,
        symptom=symptom,
        safety_impact=safety_impact,
        production_impact=production_impact,
        priority=priority,
        created_at=created_at,
    )

    # Create Work Order
    work_order = WorkOrder(
        wo_id=f"WO{len(work_orders) + 1:03}",
        request_id=request.request_id,
        asset_id=asset.asset_id,
        status="new",
        skill_required=skill_required,
        technician_id=None,
        lock_out_confirmed=False,
        lock_number=None,
        due_by=due_by,
        started_at=None,
        completed_at=None,
        closed_at=None,
    )

    # Store records
    assets.append(asset)
    requests.append(request)
    work_orders.append(work_order)

    return asset, request, work_order

def get_open_breakdown_requests(requests, work_orders):
    """Return requests whose work orders are not completed or closed."""
    work_orders_by_request = {
        work_order.request_id: work_order for work_order in work_orders
    }
    return [
        request for request in requests
        if (
            request.request_id not in work_orders_by_request
            or work_orders_by_request[request.request_id].status.lower()
            not in {"completed", "closed"}
        )
    ]
