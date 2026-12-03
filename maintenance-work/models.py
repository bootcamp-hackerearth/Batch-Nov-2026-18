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
