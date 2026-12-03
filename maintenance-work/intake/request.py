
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
