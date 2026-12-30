
from sqlalchemy import select, func

from models import Asset, BreakdownRequest, Technician, WorkOrder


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

    if work_order.status != "new":
        raise ValueError("Only new work orders can be assigned")

    asset = db.get(Asset, work_order.asset_id)

    technicians = db.execute(
        select(Technician).where(
            Technician.shift == current_shift
        )
    ).scalars().all()


    candidates = [
        technician
        for technician in technicians
        if work_order.skill_required in technician.skills
    ]


    if not candidates and work_order.status == "new":
        request = db.get(
            BreakdownRequest,
            work_order.request_id
        )

        if request and request.priority == "P1":
            on_call_technicians = db.execute(
                select(Technician).where(
                    Technician.on_call.is_(True)
                )
            ).scalars().all()

            candidates = [
                technician
                for technician in on_call_technicians
                if work_order.skill_required in technician.skills
            ]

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

 
    selected = min(
        candidates,
        key=technician_load
    )

    work_order.technician_id = selected.tech_id
    work_order.status = "assigned"

    db.commit()

    return selected.tech_id
