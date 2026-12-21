from datetime import datetime, timedelta, timezone
from typing import Optional

VALID_SAFETY_IMPACTS = {"none", "minor", "major"}
VALID_PRODUCTION_IMPACTS = {"none", "partial", "line_down"}
VALID_CRITICALITIES = {"A", "B", "C"}


def calculate_priority(
    safety_impact: str,
    production_impact: str,
    criticality: str,
) -> str:
  if safety_impact == "major" or production_impact == "line_down":
    return "P1"
  if (
      safety_impact == "minor"
      or production_impact == "partial"
      or criticality == "A"
  ):
    return "P2"
  if production_impact == "none":
    return "P3"
  return "P4"


def calculate_due_by(
    priority: str,
    created_at: Optional[datetime] = None,
) -> datetime:
  base = created_at or datetime.now(timezone.utc)
  if priority == "P1":
    return base + timedelta(minutes=30)
  if priority == "P2":
    return base + timedelta(hours=2)
  if priority == "P3":
    return base + timedelta(hours=8)
  return base + timedelta(days=3)