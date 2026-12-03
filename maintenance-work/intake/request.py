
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


# Create a breakdown request
request1 = BreakdownRequest(
    "BR001",
    "AST001",
    "Operator",
    "Motor is overheating",
    "minor",
    "partial",
    "P2",
    "2026-12-02 10:30"
)

print("Request ID:", request1.request_id)
print("Asset ID:", request1.asset_id)
print("Reported By:", request1.reported_by)
print("Symptom:", request1.symptom)
print("Safety Impact:", request1.safety_impact)
print("Production Impact:", request1.production_impact)
print("Priority:", request1.priority)
print("Created At:", request1.created_at)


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