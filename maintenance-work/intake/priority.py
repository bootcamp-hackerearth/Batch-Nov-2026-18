
def calculate_priority(
    safety_impact: str,
    production_impact: str,
    criticality: str
) -> str:
    if safety_impact == "major" or production_impact == "line_down":
        return "P1"

    elif safety_impact == "minor" or production_impact == "partial":
        return "P2"

    elif criticality == "A":
        return "P2"

    elif production_impact == "none":
        return "P3"

    else:
        return "P4"
