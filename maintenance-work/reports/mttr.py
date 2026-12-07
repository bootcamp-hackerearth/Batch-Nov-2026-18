from datetime import date, datetime
from typing import Any

from reports import MaintenanceReport, iter_closed_work_orders, run_report


def calculate_mttr(
    downtime_values: list[int]
) -> dict[str, float | int]:

    if not downtime_values:
        return {
            "mttr_min": 0,
            "count": 0
        }

    total_downtime = sum(downtime_values)
    count = len(downtime_values)

    return {
        "mttr_min": total_downtime / count,
        "count": count
    }


class MTTRReport(MaintenanceReport):
    """Generate MTTR for closed work orders and an optional asset class/date range."""

    def __init__(
        self,
        work_orders: list[Any],
        repair_records: list[Any],
        assets: list[Any],
        asset_class: str | None = None,
        from_date: date | datetime | None = None,
        to_date: date | datetime | None = None,
    ) -> None:
        self._work_orders = work_orders
        self._repair_records = repair_records
        self._assets = assets
        self._asset_class = asset_class
        self._from_date = from_date
        self._to_date = to_date

    def generate(self) -> dict[str, float | int]:
        start_date = (
            self._from_date.date()
            if isinstance(self._from_date, datetime)
            else self._from_date
        )

        end_date = (
            self._to_date.date()
            if isinstance(self._to_date, datetime)
            else self._to_date
        )

        if start_date and end_date and start_date > end_date:
            raise ValueError("From date cannot be after To date")

        downtime_values: list[int] = []

        for work_order in iter_closed_work_orders(self._work_orders):
            if work_order.closed_at is None:
                continue

            if self._asset_class:
                asset = None

                for item in self._assets:
                    if item.asset_id == work_order.asset_id:
                        asset = item
                        break

                if asset is None:
                    continue

                if asset.criticality.upper() != self._asset_class.upper():
                    continue

            closed_date = work_order.closed_at.date()

            if start_date and closed_date < start_date:
                continue

            if end_date and closed_date > end_date:
                continue

            for record in self._repair_records:
                if record.wo_id == work_order.wo_id:
                    downtime_values.append(record.downtime_min)
                    break

        return calculate_mttr(downtime_values)


def calculate_mttr_report(
    work_orders: list[Any],
    repair_records: list[Any],
    assets: list[Any],
    asset_class: str | None = None,
    from_date: date | datetime | None = None,
    to_date: date | datetime | None = None
) -> dict[str, float | int]:
    report = MTTRReport(
        work_orders,
        repair_records,
        assets,
        asset_class,
        from_date,
        to_date,
    )
    return run_report(report)
