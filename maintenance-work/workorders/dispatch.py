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
        started_at = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed_ms = (time.perf_counter() - started_at) * 1000
        log.info("%s finished in %.2f ms", func.__name__, elapsed_ms)
        return result

    return wrapper


def _filter_technicians(
    technicians, skill_required, require_on_call=False, current_shift=None
):
    """Return available technicians matching required skill and shift or on-call status."""
    matched = []
    for tech in technicians:
        if tech.absent or skill_required not in tech.skills:
            continue
        if require_on_call:
            if tech.on_call:
                matched.append(tech)
        elif current_shift is None or tech.shift == current_shift:
            matched.append(tech)
    return matched


def select_technician(work_order, asset, technicians, open_work_orders, current_shift):
    """Pick the best qualified technician using TDD Section 15 rules (F-04, R-03)."""
    candidates = _filter_technicians(
        technicians,
        skill_required=work_order.skill_required,
        require_on_call=False,
        current_shift=current_shift,
    )

    if not candidates and work_order.priority == "P1":
        candidates = _filter_technicians(
            technicians,
            skill_required=work_order.skill_required,
            require_on_call=True,
        )

    if not candidates:
        return None

    same_zone = [tech for tech in candidates if tech.zone == asset.zone]
    pool = same_zone if same_zone else candidates
    return min(
        pool, key=lambda tech: (open_work_orders.get(tech.tech_id, 0), tech.tech_id)
    )


@log_step
@require_matching_asset("R-03")
@require_status({"new"}, "F-03")
def assign_technician(
    work_order,
    asset,
    technicians,
    open_work_orders=None,
    current_shift=None,
    active_shift=None,
):
    """Assign a technician or keep status 'new' and notify supervisor (F-04, R-03)."""
    loads = open_work_orders if open_work_orders is not None else {}
    shift = active_shift if active_shift is not None else current_shift

    chosen = select_technician(work_order, asset, technicians, loads, shift)
    if chosen is None:
        work_order.supervisor_notified = True
        raise NoTechnicianError(
            f"no qualified technician available for skill {work_order.skill_required}",
            rule_id="R-03",
        )

    transition_status(work_order, "assigned")
    work_order.technician_id = chosen.tech_id
    loads[chosen.tech_id] = loads.get(chosen.tech_id, 0) + 1
    return chosen


dispatch_work_order = assign_technician