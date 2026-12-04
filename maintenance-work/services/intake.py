from intake.priority import (
    calculate_due_by as calculate_due_by_target,
    calculate_priority as calculate_priority_value,
    update_priority as update_request_priority,
)
from intake.request import create_breakdown_request


class IntakeService:
    def create_request(
        self,
        asset_id,
        reported_by,
        symptom,
        safety_impact,
        production_impact,
        criticality,
        request_id,
        created_at=None,
    ):
        return create_breakdown_request(
            asset_id=asset_id,
            reported_by=reported_by,
            symptom=symptom,
            safety_impact=safety_impact,
            production_impact=production_impact,
            criticality=criticality,
            request_id=request_id,
            created_at=created_at,
        )

    def calculate_priority(
        self,
        safety_impact,
        production_impact,
        criticality,
    ):
        return calculate_priority_value(
            safety_impact,
            production_impact,
            criticality,
        )

    def calculate_due_by(self, priority, created_at):
        return calculate_due_by_target(priority, created_at)

    def change_priority(
        self,
        breakdown_request,
        new_priority,
        work_order=None,
    ):
        return update_request_priority(
            breakdown_request,
            new_priority,
            work_order,
        )
