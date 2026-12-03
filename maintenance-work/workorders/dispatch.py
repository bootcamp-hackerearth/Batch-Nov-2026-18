from dataclasses import dataclass


@dataclass
class Technician:
    tech_id: str
    skills: list[str]
    zone: str
    shift: str
    on_call: bool
    absent: bool


def dispatch_technician(
    technicians,
    skill_required,
    current_shift,
    asset_zone,
    priority,
    open_work_orders
):
    candidates = []

    for technician in technicians:
        if (
            skill_required in technician.skills
            and technician.shift == current_shift
            and not technician.absent
        ):
            candidates.append(technician)

    if not candidates and priority == "P1":
        for technician in technicians:
            if (
                skill_required in technician.skills
                and technician.on_call
                and not technician.absent
            ):
                candidates.append(technician)

    same_zone_candidates = []

    for technician in candidates:
        if technician.zone.lower() == asset_zone.lower():
            same_zone_candidates.append(technician)

    if not same_zone_candidates:
        return None

    same_zone_candidates.sort(
        key=lambda technician: (
            open_work_orders.get(technician.tech_id, 0),
            technician.tech_id
        )
    )

    return same_zone_candidates[0]