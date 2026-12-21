ALLOWED_TRANSITIONS: dict[str, set[str]] = {
    "new": {"assigned"},
    "assigned": {"in_progress", "waiting_parts"},
    "in_progress": {"waiting_parts", "completed"},
    "waiting_parts": {"in_progress", "completed"},
    "completed": {"closed"},
    "closed": set(),
}


def can_transition(current_status: str, next_status: str) -> bool:
  return next_status in ALLOWED_TRANSITIONS.get(current_status, set())