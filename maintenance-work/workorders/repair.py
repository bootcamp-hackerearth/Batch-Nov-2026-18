
class RepairRecord:
    def __init__(
        self,
        wo_id,
        cause_code,
        action_taken,
        downtime_min,
        root_cause_text,
        closed_by
    ):
        self.wo_id = wo_id
        self.cause_code = cause_code
        self.action_taken = action_taken
        self.downtime_min = downtime_min
        self.root_cause_text = root_cause_text
        self.closed_by = closed_by

    def __str__(self):
     return f"Work Order: {self.wo_id}, Cause: {self.cause_code}, Downtime: {self.downtime_min} minutes"


    def __repr__(self):
     return (
        f"RepairRecord(wo_id={self.wo_id!r}, "
        f"cause_code={self.cause_code!r}, "
        f"downtime_min={self.downtime_min!r})"
    )  
