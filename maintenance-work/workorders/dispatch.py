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

    # Find technicians with the required skill and current shift
    for technician in technicians:
        if (
            skill_required in technician.skills
            and technician.shift == current_shift
            and not technician.absent
        ):
            candidates.append(technician)

    # For P1, check on-call technicians if nobody is available
    if not candidates and priority == "P1":
        for technician in technicians:
            if (
                skill_required in technician.skills
                and technician.on_call
                and not technician.absent
            ):
                candidates.append(technician)

    # No suitable technician available
    if not candidates:
        return None

    # Give preference to technicians in the same zone
    same_zone_candidates = []

    for technician in candidates:
        if technician.zone.lower() == asset_zone.lower():
            same_zone_candidates.append(technician)

    # Use same-zone technicians when available
    if same_zone_candidates:
        candidates = same_zone_candidates

    # Choose the technician with the fewest open work orders
    # If tied, choose the lowest technician ID
    candidates.sort(
        key=lambda technician: (
            open_work_orders.get(technician.tech_id, 0),
            technician.tech_id
        )
    )

    return candidates[0]