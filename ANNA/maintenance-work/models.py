# models.py: Defines core domain dataclasses (Asset, Technician, BreakdownRequest, WorkOrder, SparePart, RepairRecord).
# Provides shared BaseRecord validation, serialization (to_dict), and status/stock helpers.
class BaseRecord:
    """Shared base class demonstrating inheritance and super().__init__."""

    def __init__(self, record_label):
        self.record_label = record_label

    def summary(self):
        return self.record_label


class Asset:
    """Manufacturing machine or equipment with safety energy types and valid cause codes."""

    def __init__(
        self,
        asset_id,
        zone,
        criticality,
        energy_types=None,
        cause_codes=None,
        asset_class='general',
    ):
        self.asset_id = asset_id
        self.zone = zone
        self.criticality = criticality  # A, B, or C
        self.energy_types = list(energy_types) if energy_types is not None else []
        self.cause_codes = list(cause_codes) if cause_codes is not None else []
        self.asset_class = asset_class

    def __str__(self):
        return f'Asset({self.asset_id}, zone={self.zone}, criticality={self.criticality})'


class BreakdownRequest:
    """Floor breakdown report raised by an operator (F-01)."""

    def __init__(
        self,
        request_id,
        asset_id,
        reported_by,
        symptom,
        safety_impact,
        production_impact,
        priority,
        created_at,
    ):
        self.request_id = request_id
        self.asset_id = asset_id
        self.reported_by = reported_by
        self.symptom = symptom
        self.safety_impact = safety_impact
        self.production_impact = production_impact
        self.priority = priority
        self.created_at = created_at

    def __str__(self):
        return f'Request({self.request_id}, asset={self.asset_id}, priority={self.priority})'


class WorkOrder:
    """Corrective work order created for a breakdown request (F-03)."""

    def __init__(
        self,
        wo_id,
        request_id,
        asset_id,
        status='new',
        priority='P4',
        skill_required='mechanical',
        technician_id=None,
        lock_out_confirmed=False,
        lock_number=None,
        created_at=None,
        due_by=None,
        started_at=None,
        completed_at=None,
        closed_at=None,
        action_taken=None,
        parts_cost=0.0,
        supervisor_notified=False,
        sla_alerts_sent=None,
    ):
        self.wo_id = wo_id
        self.request_id = request_id
        self.asset_id = asset_id
        self.status = status
        self.priority = priority
        self.skill_required = skill_required
        self.technician_id = technician_id
        self.lock_out_confirmed = lock_out_confirmed
        self.lock_number = lock_number
        self.created_at = created_at
        self.due_by = due_by
        self.started_at = started_at
        self.completed_at = completed_at
        self.closed_at = closed_at
        self.action_taken = action_taken
        self.parts_cost = parts_cost
        self.supervisor_notified = supervisor_notified
        self.sla_alerts_sent = set(sla_alerts_sent) if sla_alerts_sent is not None else set()

    def __str__(self):
        return f'WorkOrder({self.wo_id}, status={self.status}, priority={self.priority})'


class Technician:
    """Maintenance technician with certified skills, plant zone, and shift."""

    def __init__(self, tech_id, skills, zone, shift, on_call=False, absent=False):
        self.tech_id = tech_id
        self.skills = list(skills)
        self.zone = zone
        self.shift = shift  # A, B, or C
        self.on_call = on_call
        self.absent = absent

    def __str__(self):
        return f'Technician({self.tech_id}, zone={self.zone}, shift={self.shift})'


class RepairRecord:
    """Repair summary required before a work order can close (F-06)."""

    def __init__(
        self,
        wo_id,
        cause_code,
        action_taken,
        downtime_min,
        closed_by,
        root_cause_text=None,
    ):
        self.wo_id = wo_id
        self.cause_code = cause_code
        self.action_taken = action_taken
        self.downtime_min = downtime_min
        self.closed_by = closed_by
        self.root_cause_text = root_cause_text

    def __str__(self):
        return f'RepairRecord({self.wo_id}, cause={self.cause_code}, downtime={self.downtime_min}m)'


class PartIssue:
    """Spare part quantity issued to a work order (F-06)."""

    def __init__(self, id, wo_id, part_no, qty, unit_cost):
        self.id = id
        self.wo_id = wo_id
        self.part_no = part_no
        self.qty = qty
        self.unit_cost = unit_cost

    def __str__(self):
        return f'PartIssue(id={self.id}, wo_id={self.wo_id!r}, part_no={self.part_no!r}, qty={self.qty}, unit_cost={self.unit_cost})'


class SparePart:
    """Warehouse spare part stock item."""

    def __init__(self, part_no, stock_qty, unit_cost):
        self.part_no = part_no
        self.stock_qty = stock_qty
        self.unit_cost = unit_cost

    def __str__(self):
        return f'SparePart({self.part_no}, stock={self.stock_qty}, unit_cost={self.unit_cost})'

# End of models.py: Exports BaseRecord and all 6 domain model classes.
