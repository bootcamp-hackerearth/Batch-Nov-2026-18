from datetime import datetime, timedelta
from typing import Any

from config import REPEAT_WINDOW_DAYS
from reports import MaintenanceReport, iter_closed_work_orders, run_report


class RepeatFailureReport(MaintenanceReport):
    """Find closed work orders with the same asset and cause within a time window."""

    def __init__(
        self,
        work_orders: list[Any],
        repair_records: list[Any],
        requests: list[Any],
        window_days: int = REPEAT_WINDOW_DAYS,
    ) -> None:
        self._work_orders = work_orders
        self._repair_records = repair_records
        self._requests = requests
        self._window_days = window_days

    def generate(self) -> list[dict[str, Any]]:
        repair_by_wo = {
            record.wo_id: record
            for record in self._repair_records
        }

        request_by_id = {
            request.request_id: request
            for request in self._requests
        }

        failures: dict[
            tuple[str, str],
            list[tuple[str, datetime]]
        ] = {}

        for work_order in iter_closed_work_orders(self._work_orders):
            repair = repair_by_wo.get(work_order.wo_id)
            request = request_by_id.get(work_order.request_id)

            if repair is None or request is None:
                continue

            key = (work_order.asset_id, repair.cause_code)

            if key not in failures:
                failures[key] = []

            failures[key].append((
                work_order.wo_id,
                request.created_at
            ))

        repeat_failures: list[dict[str, Any]] = []

        for (asset_id, cause_code), records in failures.items():
            records.sort(key=lambda record: record[1])
            repeated_work_orders: set[str] = set()

            for i in range(len(records)):
                for j in range(i + 1, len(records)):
                    difference = records[j][1] - records[i][1]

                    if difference <= timedelta(days=self._window_days):
                        repeated_work_orders.add(records[i][0])
                        repeated_work_orders.add(records[j][0])

            if repeated_work_orders:
                repeat_failures.append({
                    "asset_id": asset_id,
                    "cause_code": cause_code,
                    "wo_ids": sorted(repeated_work_orders)
                })

        # Display older repeat-failure groups first and the newest at the bottom.
        request_by_wo = {
            work_order.wo_id: request_by_id.get(work_order.request_id)
            for work_order in self._work_orders
        }

        def latest_failure_date(failure):
            dates = []
            for wo_id in failure["wo_ids"]:
                request = request_by_wo.get(wo_id)
                if request is not None:
                    dates.append(request.created_at)
            return max(dates) if dates else datetime.min

        repeat_failures.sort(key=latest_failure_date)
        return repeat_failures


def find_repeat_failures(
    work_orders: list[Any],
    repair_records: list[Any],
    requests: list[Any],
    window_days: int = REPEAT_WINDOW_DAYS
) -> list[dict[str, Any]]:
    report = RepeatFailureReport(
        work_orders,
        repair_records,
        requests,
        window_days,
    )
    return run_report(report)
