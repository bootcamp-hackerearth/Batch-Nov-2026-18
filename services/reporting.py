from reports.mttr import calculate_mttr
from reports.repeats import find_repeat_failures


class ReportService:
    def mttr(
        self,
        work_orders,
        repair_records,
        assets,
        period_start,
        period_end,
    ):
        return calculate_mttr(
            work_orders,
            repair_records,
            assets,
            period_start,
            period_end,
        )

    def repeat_failures(self, work_orders, repair_records):
        return find_repeat_failures(work_orders, repair_records)
