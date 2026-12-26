from dataclasses import dataclass


VALID_SKILLS = [
    "electrical",
    "mechanical",
    "hydraulic",
    "instrumentation"
]

VALID_ZONES = ["ZONE-1", "ZONE-2", "ZONE-3"]

VALID_SHIFTS = ["A", "B", "C"]


@dataclass
class Technician:
    tech_id: str
    skills: list[str]
    zone: str
    shift: str
    on_call: bool
    absent: bool


def create_technician(
    technicians,
    tech_id,
    skills,
    zone,
    shift,
    on_call,
    absent
):
    """Validate and create a technician."""

    tech_id = tech_id.strip().upper()

    if not tech_id:
        raise ValueError("Technician ID cannot be empty.")

    for technician in technicians:
        if technician.tech_id.upper() == tech_id:
            raise ValueError("This Technician ID already exists.")

    skills = [skill.strip().lower() for skill in skills if skill.strip()]

    if not skills:
        raise ValueError("At least one skill is required.")

    if not all(skill in VALID_SKILLS for skill in skills):
        raise ValueError("Invalid technician skill.")

    skills = list(dict.fromkeys(skills))

    zone = zone.strip().upper()
    shift = shift.strip().upper()

    if zone not in VALID_ZONES:
        raise ValueError("Invalid technician zone.")

    if shift not in VALID_SHIFTS:
        raise ValueError("Invalid technician shift.")

    return Technician(
        tech_id=tech_id,
        skills=skills,
        zone=zone,
        shift=shift,
        on_call=on_call,
        absent=absent
    )


VALID_SKILLS_SET = {"electrical", "mechanical", "hydraulic", "instrumentation"}


def derive_skill_required(energy_types):
    """Return the list of supported skills required by an asset's energy types.

    A technician is eligible only when possessing ALL returned skills.
    Returns an empty list when energy types are missing or unsupported.
    """
    if not energy_types:
        return []

    result = []
    for energy_type in energy_types:
        if isinstance(energy_type, str):
            normalized = energy_type.strip().lower()
            if normalized in VALID_SKILLS_SET and normalized not in result:
                result.append(normalized)

    return result


def create_workload_sort_key(open_work_orders):
    """Create a technician sort key using the current workload mapping."""
    def sort_key(technician):
        return (
            open_work_orders.get(technician.tech_id, 0),
            technician.tech_id
        )

    return sort_key


def dispatch_technician(
    technicians,
    skill_required,
    current_shift,
    asset_zone,
    priority,
    open_work_orders
):
    """Select the most suitable technician."""

    if isinstance(skill_required, str):
        required_skills = [s.strip().lower() for s in skill_required.split(",") if s.strip()]
    else:
        required_skills = [s.strip().lower() for s in skill_required if isinstance(s, str) and s.strip()]

    current_shift = current_shift.strip().upper()

    candidates = []

    # Find technicians with ALL required skills and current shift.
    for technician in technicians:
        if (
            all(skill in technician.skills for skill in required_skills)
            and technician.shift == current_shift
            and not technician.absent
        ):
            candidates.append(technician)

    # For P1, use on-call technicians if nobody is available.
    if not candidates and priority == "P1":
        for technician in technicians:
            if (
                all(skill in technician.skills for skill in required_skills)
                and technician.on_call
                and not technician.absent
            ):
                candidates.append(technician)

    if not required_skills:
        return None

    if not candidates:
        return None

    # Prefer technicians in the same zone.
    same_zone_candidates = []

    for technician in candidates:
        if technician.zone.lower() == asset_zone.lower():
            same_zone_candidates.append(technician)

    if same_zone_candidates:
        candidates = same_zone_candidates

    # Choose lowest workload, then lowest technician ID.
    candidates.sort(key=create_workload_sort_key(open_work_orders))

    return candidates[0]


def assign_best_technician(
    work_order,
    requests,
    assets,
    technicians,
    work_orders,
    current_shift
):
    # Find and assign the most suitable technician         

    request = next(
        (
            item for item in requests
            if item.request_id.upper() == work_order.request_id.upper()
        ),
        None
    )

    if request is None:
        raise ValueError("Breakdown request details not found.")

    asset = next(
        (
            item for item in assets
            if item.asset_id.upper() == work_order.asset_id.upper()
        ),
        None
    )

    if asset is None:
        raise ValueError("Asset details not found.")

    # Calculate each technician's open work orders.
    open_work_orders = {}

    for technician in technicians:
        open_work_orders[technician.tech_id] = sum(
            1
            for item in work_orders
            if (
                item.technician_id == technician.tech_id
                and item.status != "closed"
            )
        )

    selected_technician = dispatch_technician(
        technicians,
        work_order.skill_required,
        current_shift,
        asset.zone,
        request.priority,
        open_work_orders
    )

    if selected_technician is None:
        return None

    # Assign the selected technician.
    work_order.assign(selected_technician.tech_id)

    return selected_technician

def register_technician(
    technicians, tech_id, skills, zone, shift, on_call, absent
):
    """Validate, create, and add a technician to the technician list."""
    technician = create_technician(
        technicians, tech_id, skills, zone, shift, on_call, absent
    )
    technicians.append(technician)
    return technician
