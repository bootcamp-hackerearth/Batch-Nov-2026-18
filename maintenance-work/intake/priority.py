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