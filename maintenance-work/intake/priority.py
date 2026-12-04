from __future__ import annotations

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _loader import load_mod

PriorityRuleError = load_mod("exceptions.py", "mw_exceptions").PriorityRuleError

VALID_SAFETY_IMPACTS = {"none", "minor", "major"}
VALID_PRODUCTION_IMPACTS = {"none", "partial", "line_down"}


def calculate_priority(safety_impact: str, production_impact: str) -> str:
    safety = safety_impact.strip().lower()
    production = production_impact.strip().lower()
    if safety not in VALID_SAFETY_IMPACTS:
        raise PriorityRuleError(f"Invalid safety_impact: {safety_impact}")
    if production not in VALID_PRODUCTION_IMPACTS:
        raise PriorityRuleError(f"Invalid production_impact: {production_impact}")
    if safety == "major" or production == "line_down":
        return "P1"
    if safety == "minor" or production == "partial":
        return "P2"
    if safety == "none" and production == "none":
        return "P4"
    return "P3"
