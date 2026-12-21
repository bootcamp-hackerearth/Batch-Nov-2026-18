from typing import Dict, List, Optional, Set


def select_technician(
    technicians: List,
    skill_required: str,
    shift: str,
    asset_zone: Optional[str],
    open_counts: Dict[str, int],
    absent_ids: Optional[Set[str]] = None,
    is_p1: bool = False,
):
  absent = absent_ids or set()
  candidates = [
      t
      for t in technicians
      if t.tech_id not in absent
      and skill_required in (t.skills or [])
      and t.shift == shift
  ]
  if not candidates and is_p1:
    candidates = [
        t
        for t in technicians
        if t.tech_id not in absent
        and skill_required in (t.skills or [])
        and t.on_call
    ]
  if not candidates:
    return None
  candidates.sort(
      key=lambda t: (
          0 if asset_zone and t.zone == asset_zone else 1,
          open_counts.get(t.tech_id, 0),
          t.tech_id,
      )
  )
  return candidates[0]