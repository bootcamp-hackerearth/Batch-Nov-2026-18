
from sqlalchemy import select, func

from models import Asset, Technician, WorkOrder


OPEN_STATUSES = [
    "new",
    "assigned",
    "in_progress",
    "waiting_parts"
]


def assign_technician(db, wo_id, current_shift):
    work_order = db.get(WorkOrder, wo_id)

    if work_order is None:
        raise ValueError("Work order not found")

    asset = db.get(Asset, work_order.asset_id)

    candidates = db.execute(
        select(Technician).where(
            Technician.skills.contains([work_order.skill_required]),
            Technician.shift == current_shift
        )
    ).scalars().all()

    if not candidates and work_order.status == "new":
        request = db.get(
            __import__("models").BreakdownRequest,
            work_order.request_id
        )

        if request and request.priority == "P1":
            candidates = db.execute(
                select(Technician).where(
                    Technician.skills.contains(
                        [work_order.skill_required]
                    ),
                    Technician.on_call.is_(True)
                )
            ).scalars().all()

    if not candidates:
        return None

    def technician_load(technician):
        count = db.execute(
            select(func.count(WorkOrder.wo_id)).where(
                WorkOrder.technician_id == technician.tech_id,
                WorkOrder.status.in_(OPEN_STATUSES)
            )
        ).scalar_one()

        same_zone = technician.zone == asset.zone

        return (
            0 if same_zone else 1,
            count,
            technician.tech_id
        )

    selected = min(candidates, key=technician_load)

    work_order.technician_id = selected.tech_id
    work_order.status = "assigned"

    db.commit()

    return selected.tech_id
