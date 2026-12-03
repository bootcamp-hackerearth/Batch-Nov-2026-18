from sla.monitor import monitor_sla


class SlaService:
    def monitor(self, work_orders, requests, now=None):
        return monitor_sla(work_orders, requests, now)
