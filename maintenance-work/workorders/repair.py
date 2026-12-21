from typing import List, Optional


def validate_close_payload(
    cause_code: str,
    downtime_min: object,
    allowed_causes: Optional[List[str]],
    priority: Optional[str],
    root_cause_text: Optional[str],
) -> int:
  if (
      isinstance(downtime_min, bool)
      or not isinstance(downtime_min, int)
      or downtime_min < 0
  ):
    raise ValueError("downtime_min must be an integer >= 0")
  if allowed_causes and cause_code not in allowed_causes:
    raise ValueError("cause_code is not in asset cause_codes list")
  if priority in {"P1", "P2"} and not (
      root_cause_text and root_cause_text.strip()
  ):
    raise ValueError("root_cause_text is required for P1 and P2 work orders")
  return downtime_min