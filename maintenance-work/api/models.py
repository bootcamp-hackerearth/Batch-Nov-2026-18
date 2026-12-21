from datetime import datetime, timezone
from decimal import Decimal
from typing import TYPE_CHECKING, Any, List, Optional

from sqlalchemy import (
    JSON,
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
)

from .database import db

if TYPE_CHECKING:
  from flask_sqlalchemy.model import Model as _ModelBase
else:
  _ModelBase = db.Model


def _utc_now() -> datetime:
  return datetime.now(timezone.utc)


class Asset(_ModelBase):  # type: ignore[misc,valid-type]
  __tablename__ = "assets"

  asset_id = db.Column(String(32), primary_key=True)
  name = db.Column(String(120), nullable=False)
  asset_class = db.Column(String(32), nullable=False)
  zone = db.Column(String(32), nullable=False)
  criticality = db.Column(String(4), nullable=False, default="C")
  energy_types = db.Column(JSON, nullable=False, default=list)
  cause_codes = db.Column(JSON, nullable=False, default=list)
  created_at = db.Column(
      DateTime(timezone=True), nullable=False, default=_utc_now
  )

  if TYPE_CHECKING:

    def __init__(
        self,
        asset_id: str,
        name: str,
        asset_class: str,
        zone: str,
        criticality: str = "C",
        energy_types: Optional[List[str]] = None,
        cause_codes: Optional[List[str]] = None,
        created_at: Optional[datetime] = None,
    ) -> None: ...


class Technician(_ModelBase):  # type: ignore[misc,valid-type]
  __tablename__ = "technicians"

  tech_id = db.Column(String(32), primary_key=True)
  name = db.Column(String(120), nullable=True)
  skills = db.Column(JSON, nullable=False, default=list)
  zone = db.Column(String(32), nullable=False)
  shift = db.Column(String(8), nullable=False)
  on_call = db.Column(Boolean, nullable=False, default=False)

  if TYPE_CHECKING:

    def __init__(
        self,
        tech_id: str,
        skills: Optional[List[str]] = None,
        zone: str = "",
        shift: str = "A",
        on_call: bool = False,
        name: Optional[str] = None,
    ) -> None: ...


class BreakdownRequest(_ModelBase):  # type: ignore[misc,valid-type]
  __tablename__ = "breakdown_requests"

  request_id = db.Column(String(32), primary_key=True)
  asset_id = db.Column(String(32), ForeignKey("assets.asset_id"), nullable=False)
  reported_by = db.Column(String(64), nullable=False)
  symptom = db.Column(Text, nullable=False)
  safety_impact = db.Column(String(16), nullable=False)
  production_impact = db.Column(String(16), nullable=False)
  priority = db.Column(String(8), nullable=False)
  created_at = db.Column(
      DateTime(timezone=True), nullable=False, default=_utc_now
  )

  asset = db.relationship("Asset", backref="breakdown_requests")

  if TYPE_CHECKING:

    def __init__(
        self,
        request_id: str,
        asset_id: str,
        reported_by: str,
        symptom: str,
        safety_impact: str,
        production_impact: str,
        priority: str,
        created_at: Optional[datetime] = None,
    ) -> None: ...


class WorkOrder(_ModelBase):  # type: ignore[misc,valid-type]
  __tablename__ = "work_orders"

  wo_id = db.Column(String(32), primary_key=True)
  request_id = db.Column(
      String(32), ForeignKey("breakdown_requests.request_id"), nullable=False
  )
  asset_id = db.Column(String(32), ForeignKey("assets.asset_id"), nullable=False)
  technician_id = db.Column(
      String(32), ForeignKey("technicians.tech_id"), nullable=True
  )
  status = db.Column(String(24), nullable=False, default="new")
  skill_required = db.Column(String(32), nullable=False)
  lock_out_confirmed = db.Column(Boolean, nullable=False, default=False)
  lock_number = db.Column(String(64), nullable=True)
  due_by = db.Column(DateTime(timezone=True), nullable=True)
  started_at = db.Column(DateTime(timezone=True), nullable=True)
  completed_at = db.Column(DateTime(timezone=True), nullable=True)
  closed_at = db.Column(DateTime(timezone=True), nullable=True)
  created_at = db.Column(
      DateTime(timezone=True), nullable=False, default=_utc_now
  )

  request = db.relationship("BreakdownRequest", backref="work_orders")
  asset = db.relationship("Asset", backref="work_orders")
  technician = db.relationship("Technician", backref="work_orders")

  if TYPE_CHECKING:

    def __init__(
        self,
        wo_id: str,
        request_id: str,
        asset_id: str,
        skill_required: str,
        technician_id: Optional[str] = None,
        status: str = "new",
        lock_out_confirmed: bool = False,
        lock_number: Optional[str] = None,
        due_by: Optional[datetime] = None,
        started_at: Optional[datetime] = None,
        completed_at: Optional[datetime] = None,
        closed_at: Optional[datetime] = None,
        created_at: Optional[datetime] = None,
    ) -> None: ...


class PartIssue(_ModelBase):  # type: ignore[misc,valid-type]
  __tablename__ = "part_issues"

  id = db.Column(Integer, primary_key=True, autoincrement=True)
  wo_id = db.Column(String(32), ForeignKey("work_orders.wo_id"), nullable=False)
  part_no = db.Column(String(64), nullable=False)
  qty = db.Column(Integer, nullable=False)
  unit_cost = db.Column(Numeric(10, 2), nullable=False)
  issued_at = db.Column(
      DateTime(timezone=True), nullable=False, default=_utc_now
  )

  work_order = db.relationship("WorkOrder", backref="part_issues")

  if TYPE_CHECKING:

    def __init__(
        self,
        wo_id: str,
        part_no: str,
        qty: int,
        unit_cost: Decimal,
        issued_at: Optional[datetime] = None,
    ) -> None: ...


class RepairRecord(_ModelBase):  # type: ignore[misc,valid-type]
  __tablename__ = "repair_records"

  id = db.Column(Integer, primary_key=True, autoincrement=True)
  wo_id = db.Column(
      String(32), ForeignKey("work_orders.wo_id"), nullable=False, unique=True
  )
  cause_code = db.Column(String(64), nullable=False)
  action_taken = db.Column(Text, nullable=False)
  downtime_min = db.Column(Integer, nullable=False)
  root_cause_text = db.Column(Text, nullable=True)
  closed_by = db.Column(String(64), nullable=False)
  closed_at = db.Column(
      DateTime(timezone=True), nullable=False, default=_utc_now
  )

  work_order = db.relationship("WorkOrder", backref="repair_record")

  if TYPE_CHECKING:

    def __init__(
        self,
        wo_id: str,
        cause_code: str,
        action_taken: str,
        downtime_min: int,
        closed_by: str,
        root_cause_text: Optional[str] = None,
        closed_at: Optional[datetime] = None,
    ) -> None: ...


def set_optional_attr(obj: Any, name: str, value: Optional[Any]) -> None:
  if value is not None:
    setattr(obj, name, value)