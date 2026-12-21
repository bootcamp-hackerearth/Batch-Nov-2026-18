from typing import List, Optional

ENERGY_ISOLATION_TYPES = {"electrical", "mechanical", "hydraulic"}


def requires_lockout(energy_types: Optional[List[str]]) -> bool:
  return bool(set(energy_types or []) & ENERGY_ISOLATION_TYPES)