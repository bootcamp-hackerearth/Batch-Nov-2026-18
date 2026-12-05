
ALLOWED_SAFETY_IMPACTS = ["none", "minor", "major"]

ALLOWED_PRODUCTION_IMPACTS = ["none", "partial", "line_down"]

MAX_SYMPTOM_LENGTH = 500


class BreakdownRequest:
    def __init__(
        self,
        request_id,
        asset_id,
        reported_by,
        symptom,
        safety_impact,
        production_impact,
        priority,
        created_at
    ):
        # Validate symptom length
        if len(symptom) > MAX_SYMPTOM_LENGTH:
            raise ValueError("Symptom cannot exceed 500 characters.")

        # Validate safety impact
        safety_impact = safety_impact.strip().lower()

        if safety_impact not in ALLOWED_SAFETY_IMPACTS:
            raise ValueError("Invalid safety impact.")

        # Validate production impact
        production_impact = production_impact.strip().lower()

        if production_impact not in ALLOWED_PRODUCTION_IMPACTS:
            raise ValueError("Invalid production impact.")

        # Store breakdown details
        self.request_id = request_id
        self.asset_id = asset_id
        self.reported_by = reported_by
        self.symptom = symptom
        self.safety_impact = safety_impact
        self.production_impact = production_impact
        self.priority = priority
        self.created_at = created_at

    def get_details(self):
        return {
            "request_id": self.request_id,
            "asset_id": self.asset_id,
            "reported_by": self.reported_by,
            "symptom": self.symptom,
            "safety_impact": self.safety_impact,
            "production_impact": self.production_impact,
            "priority": self.priority,
            "created_at": self.created_at
        }
        def update_priority(self, new_priority):
         if self.status == "closed":
            raise ValueError("Cannot change priority after closure.")

         if new_priority not in ["P1", "P2", "P3", "P4"]:
            raise ValueError("Invalid priority.")

         self.priority = new_priority
         return True