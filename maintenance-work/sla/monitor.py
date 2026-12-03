from datetime import timedelta


class SLAMonitor:

    def __init__(self, work_orders):
        self.work_orders = work_orders

    def check_sla(self, current_time):

        for work_order in self.work_orders:

            if work_order.started_at is not None:
                continue

            elapsed_time = current_time - work_order.created_at

            if work_order.priority == "P1":
                if elapsed_time >= timedelta(hours=2):
                    yield work_order, "Second notification"
                elif elapsed_time >= timedelta(minutes=30):
                    yield work_order, "Notify supervisor"

            elif work_order.priority == "P2":
                if elapsed_time >= timedelta(hours=2):
                    yield work_order, "Notify supervisor"

            elif work_order.priority == "P3":
                if elapsed_time >= timedelta(hours=8):
                    yield work_order, "Response target exceeded"

            elif work_order.priority == "P4":
                if elapsed_time >= timedelta(days=3):
                    yield work_order, "Response target exceeded"