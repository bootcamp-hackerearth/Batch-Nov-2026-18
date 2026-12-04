from __future__ import annotations

from collections.abc import Iterable
from datetime import datetime, timedelta
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from config import REPEAT_WINDOW_DAYS
from _loader import load_mod

RepairRecord = load_mod("models.py", "mw_models").RepairRecord


def has_repeat_failure(
    cause_code: str,
    event_time: datetime,
    prior_repairs: Iterable[tuple[RepairRecord, datetime]],
    window_days: int | None = None,
) -> bool:
    days = REPEAT_WINDOW_DAYS if window_days is None else window_days
    cutoff = event_time - timedelta(days=days)
    target = cause_code.strip()
    for record, recorded_at in prior_repairs:
        if record.cause_code.strip() == target and cutoff <= recorded_at <= event_time:
            return True
    return False
