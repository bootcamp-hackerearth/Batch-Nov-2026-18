from exceptions import NoTechnicianError
from workorders.dispatch import dispatch_technician
from workorders.lifecycle import (
    assign as assign_work_order,
    close as close_lifecycle,
    complete as complete_work_order,
    request_parts as request_work_order_parts,
    resume as resume_work_order,
    start as start_work_order,
)
from workorders.lockout import (
    confirm_lockout as confirm_work_order_lockout,
    validate_lockout,
)
from workorders.parts import consume_parts
from workorders.repair import close_work_order as close_with_repair_record


class WorkOrderService:
    def assign(self, work_order, technician_id):
        return assign_work_order(work_order, technician_id)

    def start(self, work_order, asset):
        return start_work_order(work_order, asset)

    def request_parts(self, work_order):
        return request_work_order_parts(work_order)

    def resume(self, work_order):
        return resume_work_order(work_order)

    def complete(self, work_order):
        return complete_work_order(work_order)

    def close(self, work_order, repair_record, asset):
        return close_lifecycle(work_order, repair_record, asset)

    def dispatch(
        self,
        technicians,
        work_orders,
        asset,
        skill_required,
        current_shift,
        priority,
        absent_tech_ids=None,
    ):
        technician = dispatch_technician(
            technicians,
            work_orders,
            asset,
            skill_required,
            current_shift,
            priority,
            absent_tech_ids,
        )
        if technician is None:
            raise NoTechnicianError("no qualified technician is available")
        return technician

    def confirm_lockout(self, work_order, lock_number):
        return confirm_work_order_lockout(work_order, lock_number)

    def validate_lockout(self, asset, work_order):
        return validate_lockout(asset, work_order)

    def close_work_order(
        self,
        work_order,
        asset,
        priority,
        cause_code,
        action_taken,
        downtime_min,
        root_cause_text,
        closed_by,
        parts_used,
        stock,
    ):
        return close_with_repair_record(
            work_order=work_order,
            asset=asset,
            priority=priority,
            cause_code=cause_code,
            action_taken=action_taken,
            downtime_min=downtime_min,
            root_cause_text=root_cause_text,
            closed_by=closed_by,
            parts_used=parts_used,
            stock=stock,
        )

    def consume_parts(self, stock, parts_used):
        return consume_parts(stock, parts_used)
