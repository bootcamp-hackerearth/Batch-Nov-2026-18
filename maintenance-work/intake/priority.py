def calculate_priority(safety_impact, production_impact, criticality):

    if safety_impact == "major" or production_impact == "line_down":
        return "P1"

    elif safety_impact == "minor" or production_impact == "partial":
        return "P2"

    elif safety_impact == "none" and production_impact == "none":
        if criticality == "A":
            return "P2"
        else:
            return "P3"

    else:
        return "P4"

class PriorityMatrix:

    def __init__(self):
        self.response_targets = {
            "P1": 30,
            "P2": 120,
            "P3": 480,
            "P4": 3
        }

    def get_priority(self, safety_impact, production_impact, criticality):
        return calculate_priority(
            safety_impact,
            production_impact,
            criticality
        )

    def get_response_target(self, priority):
        return self.response_targets.get(priority)    