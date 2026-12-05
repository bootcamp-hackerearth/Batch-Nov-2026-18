
class WorkOrder:
    def __init__(
        self,
        wo_id,
        request_id,
        asset_id,
        status,
        skill_required,
        technician_id,
        lock_out_confirmed,
        lock_number,
        due_by,
        started_at,
        completed_at,
        closed_at,
        priority=None,
        created_at=None
    ):
        self.wo_id = wo_id
        self.request_id = request_id
        self.asset_id = asset_id
        self.status = status
        self.skill_required = skill_required
        self.technician_id = technician_id
        self.lock_out_confirmed = lock_out_confirmed
        self.lock_number = lock_number
        self.due_by = due_by
        self.started_at = started_at
        self.completed_at = completed_at
        self.closed_at = closed_at
        self.priority = priority
        self.created_at = created_at

    def update_priority(self, new_priority):
             if self.status == "closed":
                raise ValueError(
                    "Priority cannot be changed after work order closure."
                )
    
             allowed_priorities = ["P1", "P2", "P3", "P4"]
    
             if new_priority not in allowed_priorities:
                raise ValueError("Invalid priority.")
    
             self.priority = new_priority
             return True
        