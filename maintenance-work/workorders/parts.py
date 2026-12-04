from __future__ import annotations

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _loader import load_mod

PartIssue = load_mod("models.py", "mw_models").PartIssue


def record_part_issue(
    issue_id: str,
    wo_id: str,
    part_no: str,
    qty: int,
    unit_cost: float,
) -> PartIssue:
    return PartIssue(
        id=issue_id.strip(),
        wo_id=wo_id.strip(),
        part_no=part_no.strip(),
        qty=qty,
        unit_cost=unit_cost,
    )
