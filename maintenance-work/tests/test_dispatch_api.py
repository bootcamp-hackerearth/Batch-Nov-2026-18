from workorders.dispatch import Technician, dispatch_technician


def make_technician(tech_id, zone, shift="A", on_call=False, absent=False):
    return Technician(
        tech_id=tech_id,
        skills=["electrical"],
        zone=zone,
        shift=shift,
        on_call=on_call,
        absent=absent,
    )


def test_same_zone_preference():
    technicians = [
        make_technician("TECH001", "ZONE-2"),
        make_technician("TECH002", "ZONE-1"),
    ]

    result = dispatch_technician(
        technicians, "electrical", "A", "ZONE-1", "P2", {}
    )

    assert result is not None
    assert result.tech_id == "TECH002"


def test_lowest_workload_and_id():
    technicians = [
        make_technician("TECH002", "ZONE-1"),
        make_technician("TECH001", "ZONE-1"),
    ]

    result = dispatch_technician(
        technicians, "electrical", "A", "ZONE-1", "P2",
        {"TECH001": 1, "TECH002": 1}
    )

    assert result is not None
    assert result.tech_id == "TECH001"


def test_p1_on_call_fallback():
    technicians = [
        make_technician("TECH003", "ZONE-1", "B", on_call=True)
    ]

    result = dispatch_technician(
        technicians, "electrical", "A", "ZONE-1", "P1", {}
    )

    assert result is not None
    assert result.tech_id == "TECH003"


def test_no_technician_available():
    technicians = [
        make_technician("TECH001", "ZONE-1", "B")
    ]

    result = dispatch_technician(
        technicians, "electrical", "A", "ZONE-1", "P2", {}
    )

    assert result is None