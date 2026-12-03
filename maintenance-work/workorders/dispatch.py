from collections.abc import Callable
from functools import wraps
import logging
import time
from typing import Any

from errors import NoTechnicianError
from models import Asset, Technician, WorkOrder
from workorders.lifecycle import transition_status

log = logging.getLogger(__name__)


def log_step(func: Callable[..., Any]) -> Callable[..., Any]:
    """Decorator + closure that logs step name and execution time."""

    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed_ms = (time.perf_counter() - start) * 1000
        log.info('%s finished in %.2f ms', func.__name__, elapsed_ms)
        return result

    return wrapper


def select_technician(
    work_order: WorkOrder,
    asset: Asset,
    technicians: list[Technician],
    open_work_orders: dict[str, int],
    current_shift: str,
) -> Technician | None:
    """Pick the best qualified technician using TDD Section 15 rules (F-04, R-03)."""
    # Step 1: Qualified skill + on shift + not absent
    candidates = [
        t
        for t in technicians
        if work_order.skill_required in t.skills
        and t.shift == current_shift
        and not t.absent
    ]

    # Step 2: P1 may override shift rule and pick an on-call technician
    if not candidates and work_order.priority == 'P1':
        candidates = [
            t
            for t in technicians
            if work_order.skill_required in t.skills and t.on_call and not t.absent
        ]

    if not candidates:
        return None

    # Step 3: Prefer technicians in the same zone as the asset
    same_zone = [t for t in candidates if t.zone == asset.zone]
    pool = same_zone if same_zone else candidates

    # Step 4: Choose fewest open work orders (ties broken by lowest tech_id)
    return min(pool, key=lambda t: (open_work_orders.get(t.tech_id, 0), t.tech_id))


@log_step
def assign_technician(
    work_order: WorkOrder,
    asset: Asset,
    technicians: list[Technician],
    open_work_orders: dict[str, int],
    current_shift: str,
) -> Technician:
    """Assign a technician or keep status 'new' and notify supervisor (F-04, R-03)."""
    chosen = select_technician(work_order, asset, technicians, open_work_orders, current_shift)
    if chosen is None:
        work_order.supervisor_notified = True
        raise NoTechnicianError(
            f'no qualified technician available for skill {work_order.skill_required}',
            rule_id='R-03',
        )

    work_order.technician_id = chosen.tech_id
    transition_status(work_order, 'assigned')
    return chosen
