from datetime import datetime, timezone

VALID_CRITICALITIES = {"A", "B", "C"}
VALID_ENERGY_TYPES = {"electrical", "mechanical", "hydraulic"}
VALID_PRIORITIES = {"P1", "P2", "P3", "P4"}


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
