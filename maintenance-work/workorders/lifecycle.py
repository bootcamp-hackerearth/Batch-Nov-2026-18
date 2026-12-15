ALLOWED_TRANSITIONS = {
    "new": {"assigned"},
    "assigned": {"in_progress"},
    "in_progress": {"waiting_parts", "completed"},
    "waiting_parts": {"in_progress"},
    "completed": {"closed"},
    "closed": set(),
}


def can_transition(current_status, target_status):
    return target_status in ALLOWED_TRANSITIONS.get(current_status, set())
