from dataclasses import dataclass
from datetime import datetime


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