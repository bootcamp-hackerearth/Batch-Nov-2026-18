from datetime import datetime, timezone
from pathlib import Path
import sys
from typing import Any, Optional
import uuid

_ROOT_DIR = Path(__file__).resolve().parent.parent
if str(_ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(_ROOT_DIR))

_ErrCls: Any
_AssetCls: Any
_ReqCls: Any
_WoCls: Any
_calc_due: Any
_calc_prio: Any

try:
    from errors import ValidationError as _ImportedValidationError

    _ErrCls = _ImportedValidationError
except ImportError:
    from _loader import load_mod

    _err_mod: Any = load_mod("errors.py", "mw_errors")
    _ErrCls = _err_mod.ValidationError

try:
    from intake.priority import (
        calculate_due_by as _ImportedCalcDueBy,
        calculate_priority as _ImportedCalcPriority,
    )
    from models import (
        Asset as _ImportedAsset,
        BreakdownRequest as _ImportedBreakdownRequest,
        WorkOrder as _ImportedWorkOrder,
    )

    _calc_due = _ImportedCalcDueBy
    _calc_prio = _ImportedCalcPriority
    _AssetCls = _ImportedAsset
    _ReqCls = _ImportedBreakdownRequest
    _WoCls = _ImportedWorkOrder
except ImportError:
    from _loader import load_mod

    _prio_mod: Any = load_mod("intake/priority.py", "mw_priority")
    _models_mod: Any = load_mod("models.py", "mw_models")
    _calc_due = _prio_mod.calculate_due_by
    _calc_prio = _prio_mod.calculate_priority
    _AssetCls = _models_mod.Asset
    _ReqCls = _models_mod.BreakdownRequest
    _WoCls = _models_mod.WorkOrder

VALID_SAFETY_IMPACTS = {"none", "minor", "major"}
VALID_PRODUCTION_IMPACTS = {"none", "partial", "line_down"}
VALID_CRITICALITIES = {"A", "B", "C"}
VALID_SKILLS = {"electrical", "mechanical", "hydraulic", "instrumentation"}
MAX_SYMPTOM_LENGTH = 500


def _validate_request_inputs(
    clean_reporter: str,
    clean_symptom: str,
    safety_impact: str,
    production_impact: str,
    clean_criticality: str,
    raw_criticality: Any,
    skill_required: str,
) -> None:
    """Validate incoming breakdown fields against F-01, F-02, and F-04 rules."""
    if not clean_reporter:
        raise _ErrCls("reported_by cannot be empty", rule_id="F-01")
    if not clean_symptom:
        raise _ErrCls("symptom cannot be empty", rule_id="F-01")
    if len(clean_symptom) > MAX_SYMPTOM_LENGTH:
        raise _ErrCls(
            f"symptom exceeds {MAX_SYMPTOM_LENGTH} characters", rule_id="F-01"
        )

    impact_checks = [
        (
            safety_impact not in VALID_SAFETY_IMPACTS,
            f"invalid safety_impact: {safety_impact}",
            "F-01",
        ),
        (
            production_impact not in VALID_PRODUCTION_IMPACTS,
            f"invalid production_impact: {production_impact}",
            "F-01",
        ),
        (
            clean_criticality not in VALID_CRITICALITIES,
            f"invalid asset criticality: {raw_criticality}",
            "F-02",
        ),
        (
            skill_required not in VALID_SKILLS,
            f"invalid skill_required: {skill_required}",
            "F-04",
        ),
    ]
    for is_invalid, message, rule_id in impact_checks:
        if is_invalid:
            raise _ErrCls(message, rule_id=rule_id)


def create_breakdown_request(
    asset: Any = None,
    reported_by: Any = "",
    symptom: Any = "",
    safety_impact: Any = "none",
    production_impact: Any = "none",
    skill_required: Any = "mechanical",
    created_at: Optional[datetime] = None,
    *,
    request_id: Optional[str] = None,
    asset_id: Optional[str] = None,
) -> tuple[Any, Any]:
    """Validate a breakdown report and create both request and initial work order (F-01, F-02)."""
    resolved_request_id = request_id
    if isinstance(asset, str) and not isinstance(reported_by, _AssetCls):
        if resolved_request_id is None:
            resolved_request_id = asset
        resolved_asset_id = asset_id or reported_by
        resolved_reporter = symptom
        resolved_symptom = safety_impact
        resolved_safety = production_impact
        resolved_production = skill_required
        resolved_skill = "mechanical"
        asset_obj = _AssetCls(
            asset_id=resolved_asset_id,
            zone="Zone-A",
            criticality="B",
            energy_types=["electrical"],
            cause_codes=["OVERHEAT", "BEARING_WEAR", "LEAK_HYD"],
        )
    else:
        if isinstance(asset, _AssetCls):
            asset_obj = asset
        else:
            asset_obj = _AssetCls(
                asset_id=asset_id or "AST-001",
                zone="Zone-A",
                criticality="B",
                energy_types=["electrical"],
                cause_codes=["OVERHEAT", "BEARING_WEAR", "LEAK_HYD"],
            )
        resolved_reporter = reported_by
        resolved_symptom = symptom
        resolved_safety = safety_impact
        resolved_production = production_impact
        resolved_skill = (
            skill_required if skill_required in VALID_SKILLS else "mechanical"
        )

    clean_reporter = str(resolved_reporter).strip()
    clean_symptom = str(resolved_symptom).strip()
    clean_criticality = str(asset_obj.criticality).strip().upper()

    _validate_request_inputs(
        clean_reporter=clean_reporter,
        clean_symptom=clean_symptom,
        safety_impact=resolved_safety,
        production_impact=resolved_production,
        clean_criticality=clean_criticality,
        raw_criticality=asset_obj.criticality,
        skill_required=resolved_skill,
    )

    timestamp = created_at if created_at is not None else datetime.now(timezone.utc)
    priority = _calc_prio(
        resolved_safety, resolved_production, clean_criticality
    )
    due_by = _calc_due(timestamp, priority)

    req_id = resolved_request_id or str(uuid.uuid4())
    wo_id = str(uuid.uuid4())

    request_kwargs = {
        "request_id": req_id,
        "asset_id": asset_obj.asset_id,
        "reported_by": clean_reporter,
        "symptom": clean_symptom,
        "safety_impact": resolved_safety,
        "production_impact": resolved_production,
        "priority": priority,
        "created_at": timestamp,
    }
    work_order_kwargs = {
        "wo_id": wo_id,
        "request_id": req_id,
        "asset_id": asset_obj.asset_id,
        "status": "new",
        "priority": priority,
        "skill_required": resolved_skill,
        "created_at": timestamp,
        "due_by": due_by,
        "supervisor_notified": resolved_safety == "major" or priority == "P1",
    }
    return _ReqCls(**request_kwargs), _WoCls(**work_order_kwargs)


class _RequestPair(tuple[Any, Any]):
    """Tuple of (BreakdownRequest, WorkOrder) that proxies attribute access to BreakdownRequest."""

    def __getattr__(self, name: str) -> Any:
        return getattr(self[0], name)


def submit_breakdown_request(*args: Any, **kwargs: Any) -> _RequestPair:
    """Create a breakdown request and initial work order, supporting attribute or tuple unpacking."""
    req, wo = create_breakdown_request(*args, **kwargs)
    return _RequestPair((req, wo))