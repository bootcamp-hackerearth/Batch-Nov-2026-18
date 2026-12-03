class WorkOrderLifecycle:

    def __init__(self, work_order):
        self.work_order = work_order

    def assign(self, technician_id):
        if self.work_order.status == "new":
            self.work_order.technician_id = technician_id
            self.work_order.status = "assigned"
            return True

        return False

    def start(self):
        if self.work_order.status == "assigned":
            self.work_order.status = "in_progress"
            return True

        return False

    def request_parts(self):
        if self.work_order.status == "in_progress":
            self.work_order.status = "waiting_parts"
            return True

        return False

    def resume(self):
        if self.work_order.status == "waiting_parts":
            self.work_order.status = "in_progress"
            return True

        return False

    def complete(self):
        if self.work_order.status == "in_progress":
            self.work_order.status = "completed"
            return True

        return False

    def close(self):
        if self.work_order.status == "completed":
            self.work_order.status = "closed"
            return True

        return False