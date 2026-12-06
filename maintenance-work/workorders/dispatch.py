from decorators import logged, timed
from models import Asset, Technician, WorkOrder


@logged
@timed
def dispatch_technician(
    technicians: list[Technician],
    work_orders: list[WorkOrder],
    asset: Asset,
    skill_required: str,
    current_shift: str,
    priority: str,
    absent_tech_ids: set[str] | None = None,
) -> Technician | None:
    absent_tech_ids = absent_tech_ids or set()

    candidates = [
        technician
        for technician in technicians
        if technician.can_handle(skill_required, current_shift, asset.zone)
        and technician.tech_id not in absent_tech_ids
    ]

    if not candidates and priority == "P1":
        candidates = [
            technician
            for technician in technicians
            if skill_required in technician.skills
            and technician.on_call
            and not technician.absent
            and technician.tech_id not in absent_tech_ids
        ]

    if not candidates:
        return None

    same_zone_candidates = [
        technician for technician in candidates if technician.zone == asset.zone
    ]

    if not same_zone_candidates:
        return None

    open_counts: dict[str, int] = {}
    for work_order in work_orders:
        if work_order.is_open() and work_order.technician_id:
            open_counts[work_order.technician_id] = (
                open_counts.get(work_order.technician_id, 0) + 1
            )

    return min(
        same_zone_candidates,
        key=lambda technician: (
            open_counts.get(technician.tech_id, 0),
            technician.tech_id,
        ),
    )
