from workorders.dispatch import dispatch_technician, derive_skill_required


def _tech(tech_id, skills, zone="ZONE-1", shift="A", on_call=False, absent=False):
    from dataclasses import dataclass
    @dataclass
    class T:
        tech_id: str
        skills: list
        zone: str
        shift: str
        on_call: bool
        absent: bool
    return T(tech_id, skills, zone, shift, on_call, absent)


def test_derive_skill_required_all():
    assert derive_skill_required(["electrical", "mechanical"]) == ["electrical", "mechanical"]
    assert derive_skill_required(["electrical", "mechanical", "hydraulic"]) == ["electrical", "mechanical", "hydraulic"]
    assert derive_skill_required([]) == []
    assert derive_skill_required(["foo"]) == []
    assert derive_skill_required(None) == []


def test_all_skills_required_dispatch():
    t_full = _tech("T1", ["electrical", "mechanical", "hydraulic"])
    t_partial = _tech("T2", ["electrical", "mechanical"])
    selected = dispatch_technician([t_full, t_partial], ["electrical", "mechanical", "hydraulic"], "A", "ZONE-1", "P2", {"T1": 0, "T2": 0})
    assert selected.tech_id == "T1"


def test_missing_one_skill_cannot_be_assigned():
    t_partial = _tech("T2", ["electrical", "mechanical"])
    selected = dispatch_technician([t_partial], ["electrical", "mechanical", "hydraulic"], "A", "ZONE-1", "P2", {"T2": 0})
    assert selected is None


def test_pump_qualified_technician():
    t_pump = _tech("TP", ["electrical", "mechanical", "hydraulic"])
    selected = dispatch_technician([t_pump], ["electrical", "mechanical", "hydraulic"], "A", "ZONE-1", "P2", {"TP": 0})
    assert selected is not None
    assert selected.tech_id == "TP"


def test_p1_oncall_enforces_all_skills():
    t_oncall_partial = _tech("O1", ["electrical", "mechanical"], on_call=True)
    t_oncall_full = _tech("O2", ["electrical", "mechanical", "hydraulic"], on_call=True)
    selected = dispatch_technician([t_oncall_partial, t_oncall_full], ["electrical", "mechanical", "hydraulic"], "B", "ZONE-1", "P1", {"O1": 0, "O2": 0})
    assert selected.tech_id == "O2"


def test_zone_shift_workload_rules():
    t1 = _tech("Z1", ["electrical"], zone="ZONE-1", shift="A")
    t2 = _tech("Z2", ["electrical"], zone="ZONE-2", shift="A")
    # workload: Z2 has 0, Z1 has 5 -> pick Z2? but zone preference first
    selected = dispatch_technician([t1, t2], ["electrical"], "A", "ZONE-1", "P2", {"Z1": 5, "Z2": 0})
    assert selected.tech_id == "Z1"  # same zone preferred
