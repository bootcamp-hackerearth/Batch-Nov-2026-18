from __future__ import annotations

from dataclasses import dataclass


@dataclass
class RepairRecord:
    """Represents repair details recorded when closing a corrective work order."""

    wo_id: str
    cause_code: str
    action_taken: str
    downtime_min: int
    root_cause_text: str | None = None
    closed_by: str = ""

    def __post_init__(self) -> None:
        self.cause_code = self.cause_code.strip()
        self.action_taken = self.action_taken.strip()
        if not isinstance(self.downtime_min, int) or self.downtime_min < 0:
            raise ValueError("downtime_min must be a whole number >= 0")


@dataclass
class PartIssue:
    """Represents spare parts issued against a corrective work order."""

    id: str
    wo_id: str
    part_no: str
    qty: int
    unit_cost: float

    def __post_init__(self) -> None:
        if self.qty <= 0:
            raise ValueError("qty must be greater than 0")
        if self.unit_cost < 0:
            raise ValueError("unit_cost cannot be negative")

    @property
    def total_cost(self) -> float:
        return round(self.qty * self.unit_cost, 2)