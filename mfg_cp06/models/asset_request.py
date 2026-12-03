from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone


@dataclass
class Asset:
    """Represents a plant asset and its valid breakdown cause codes."""

    asset_id: str
    zone: str
    criticality: str
    energy_types: list[str] = field(default_factory=list)
    cause_codes: list[str] = field(default_factory=list)

    def supports_cause(self, cause_code: str) -> bool:
        return cause_code in self.cause_codes

    def requires_lockout(self) -> bool:
        hazardous = {"electrical", "mechanical", "hydraulic"}
        return any(e.strip().lower() in hazardous for e in self.energy_types)


@dataclass
class BreakdownRequest:
    """Represents a breakdown request reported from the shop floor."""

    request_id: str
    asset_id: str
    reported_by: str
    symptom: str
    safety_impact: str = "none"
    production_impact: str = "none"
    priority: str = "P4"
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def __post_init__(self) -> None:
        self.symptom = self.symptom.strip()
        if len(self.symptom) > 500:
            raise ValueError("symptom cannot exceed 500 characters")