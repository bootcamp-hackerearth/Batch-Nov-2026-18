# workorders/dispatch.py: Assigns qualified, available technicians to open WorkOrders.
from functools import wraps
import logging
import time

from errors import NoTechnicianError
from workorders.lifecycle import check_matching_asset, check_status, transition_status

log = logging.getLogger(__name__)


def log_step(func):
    """Decorator that logs step name and execution time."""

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
    candidates = []
    for tech in technicians:
        if work_order.skill_required in tech.skills and tech.shift == current_shift and not tech.absent:
            candidates.append(tech)

    if not candidates and work_order.priority == 'P1':
        for tech in technicians:
            if work_order.skill_required in tech.skills and tech.on_call and not tech.absent:
                candidates.append(tech)

    if not candidates:
        return None

    same_zone = []
    for tech in candidates:
        if tech.zone == asset.zone:
            same_zone.append(tech)

    if same_zone:
        pool = same_zone
    else:
        pool = candidates

    best_tech = pool[0]
    best_score = (open_work_orders.get(best_tech.tech_id, 0), best_tech.tech_id)
    for tech in pool[1:]:
        score = (open_work_orders.get(tech.tech_id, 0), tech.tech_id)
        if score < best_score:
            best_tech = tech
            best_score = score
    return best_tech


@log_step
def assign_technician(work_order, asset, technicians, open_work_orders, current_shift):
    """Assign a technician or raise NoTechnicianError and notify supervisor (F-04, R-03)."""
    check_matching_asset(work_order, asset, 'R-03')
    check_status(work_order, {'new'}, 'assign_technician', 'F-03')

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
