class MTTRReport:

    def __init__(self, repair_records, closed_work_orders):
        self.repair_records = repair_records
        self.closed_work_orders = closed_work_orders

    def calculate(self):
        total_downtime = 0

        for record in self.repair_records:
            if record.wo_id in self.closed_work_orders:
                total_downtime += record.downtime_min

        if len(self.closed_work_orders) == 0:
            return 0

        return total_downtime / len(self.closed_work_orders)

    def __str__(self):
        return f"MTTR: {self.calculate()} minutes"


def calculate_mttr(repair_records, closed_work_orders):
    report = MTTRReport(repair_records, closed_work_orders)
    return report.calculate()