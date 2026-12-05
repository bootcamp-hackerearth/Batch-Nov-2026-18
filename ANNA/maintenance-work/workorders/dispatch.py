# workorders/dispatch.py: Assigns qualified, available technicians to open WorkOrders.
# Balances workload by active_jobs and updates technician availability.
from functools import wraps
import logging
import time

from errors import NoTechnicianError
from workorders.lifecycle import require_matching_asset, require_status, transition_status

log = logging.getLogger(__name__)


def log_step(func):
    """Decorator + closure that logs step name and execution time."""

    @wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed_ms = (time.perf_counter() - start) * 1000
        log.info('%s finished in %.2f ms', func.__name__, elapsed_ms)
        return result

    return wrapper


def select_technician(work_order, asset, technicians, open_work_orders, current_shift):
    """Pick the best qualified technician using TDD Section 15 rules (F-04, R-03)."""
    candidates = [
        t
        for t in technicians
        if work_order.skill_required in t.skills
        and t.shift == current_shift
        and not t.absent
    ]

    if not candidates and work_order.priority == 'P1':
        candidates = [
            t
            for t in technicians
            if work_order.skill_required in t.skills and t.on_call and not t.absent
        ]

    if not candidates:
        return None

    same_zone = [t for t in candidates if t.zone == asset.zone]
    pool = same_zone if same_zone else candidates
    return min(pool, key=lambda t: (open_work_orders.get(t.tech_id, 0), t.tech_id))


@log_step
@require_matching_asset('R-03')
@require_status({'new'}, 'F-03')
def assign_technician(work_order, asset, technicians, open_work_orders, current_shift):
    """Assign a technician or keep status 'new' and notify supervisor (F-04, R-03)."""
    chosen = select_technician(work_order, asset, technicians, open_work_orders, current_shift)
    if chosen is None:
        work_order.supervisor_notified = True
        raise NoTechnicianError(
            f'no qualified technician available for skill {work_order.skill_required}',
            rule_id='R-03',
        )

    transition_status(work_order, 'assigned')
    work_order.technician_id = chosen.tech_id
    open_work_orders[chosen.tech_id] = open_work_orders.get(chosen.tech_id, 0) + 1
    return chosen

# End of workorders/dispatch.py: Returns assigned Technician from assign_technician().
