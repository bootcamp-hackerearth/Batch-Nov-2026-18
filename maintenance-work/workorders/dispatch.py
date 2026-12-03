def create_eligibility_checker(required_skill, zone, current_shift, priority):

    def is_eligible(technician):
        if required_skill not in technician.skills:
            return False

        if technician.zone != zone:
            return False

        if technician.shift == current_shift:
            return True

        if priority == "P1" and technician.on_call:
            return True

        return False

    return is_eligible


def dispatch(technicians, required_skill, zone, current_shift, priority, open_work_orders):

    check_technician = create_eligibility_checker(
        required_skill, zone, current_shift, priority
    )

    eligible_technicians = []

    for technician in technicians:
        if check_technician(technician):
            eligible_technicians.append(technician)

    eligible_technicians.sort(
        key=lambda technician: open_work_orders.get(technician.tech_id, 0)
    )

    if eligible_technicians:
        return eligible_technicians[0]

    return None