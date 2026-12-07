from abc import ABC, abstractmethod
from typing import Any, Iterator


class MaintenanceReport(ABC):
    """Common interface for the maintenance reports in this package."""

    @abstractmethod
    def generate(self) -> Any:
        """Generate the report result."""
        raise NotImplementedError


def run_report(report: MaintenanceReport) -> Any:
    """Run any maintenance report through its common interface."""
    return report.generate()


def iter_closed_work_orders(work_orders: list[Any]) -> Iterator[Any]:
    """Yield closed work orders one at a time."""
    for work_order in work_orders:
        if work_order.status == "closed":
            yield work_order
