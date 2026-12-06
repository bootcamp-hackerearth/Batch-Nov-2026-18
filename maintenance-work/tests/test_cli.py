from datetime import datetime, timezone

import pytest

import cli
from models import WorkOrder

DUE_BY = datetime(2026, 12, 4, 9, 0, tzinfo=timezone.utc)


def make_work_order(status, lock_number=None):
    return WorkOrder(
        wo_id="WO-001",
        request_id="REQ-001",
        asset_id="A-001",
        status=status,
        skill_required="electrical",
        technician_id="T-001" if status != "new" else None,
        lock_out_confirmed=lock_number is not None,
        lock_number=lock_number,
        due_by=DUE_BY,
    )


def test_display_menu_lists_all_options(capsys):
    cli.display_menu()
    output = capsys.readouterr().out

    for number in range(1, 18):
        assert f"{number}." in output
    assert "0. Exit" in output


def test_interactive_menu_starts_empty():
    app = cli.MaintenanceCLI()

    assert app.assets == []
    assert app.requests == []
    assert app.work_orders == []
    assert app.technicians == []
    assert app.part_issues == []
    assert app.repair_records == []
    assert app.spare_stock == {}


def test_view_work_orders_is_empty_before_request(capsys):
    app = cli.MaintenanceCLI()
    app.view_work_orders()

    assert "No work orders found." in capsys.readouterr().out


def test_created_request_appears_in_work_order_view(monkeypatch, capsys):
    app = cli.MaintenanceCLI()
    inputs = iter(
        [
            "A-100",
            "Zone 1",
            "A",
            "electrical",
            "CAUSE-01",
            "electrical",
            "Operator",
            "Pump stopped",
            "none",
            "none",
        ]
    )
    monkeypatch.setattr("builtins.input", lambda prompt="": next(inputs))

    app.create_breakdown_request()
    capsys.readouterr()
    app.view_work_orders()
    output = capsys.readouterr().out

    assert "WO-001" in output
    assert "A-100" in output


def test_main_exits_on_zero(monkeypatch, capsys):
    monkeypatch.setattr("builtins.input", lambda prompt="": "0")

    assert cli.main() == 0
    assert "Thank you for using MFG-CP-06!" in capsys.readouterr().out


def test_invalid_menu_choice_reports_invalid_choice(monkeypatch, capsys):
    inputs = iter(["99", "0"])
    monkeypatch.setattr("builtins.input", lambda prompt="": next(inputs))

    assert cli.main() == 0
    output = capsys.readouterr().out

    assert "Invalid choice. Enter a number from 0 to 17." in output
    assert "This feature is not implemented yet." not in output


@pytest.mark.parametrize(
    "status",
    ["new", "assigned", "in_progress", "waiting_parts", "closed"],
)
def test_close_rejects_non_completed_work_order_before_prompts(
    monkeypatch, capsys, status
):
    app = cli.MaintenanceCLI()
    app.work_orders.append(make_work_order(status))

    inputs = iter(["WO-001"])
    monkeypatch.setattr("builtins.input", lambda prompt="": next(inputs))

    app.close_work_order()
    output = capsys.readouterr().out

    assert f"cannot close work order from status {status}" in output


def test_confirm_lockout_rejects_closed_work_order(monkeypatch, capsys):
    app = cli.MaintenanceCLI()
    app.work_orders.append(
        make_work_order("closed", lock_number="LOCK-001")
    )

    inputs = iter(["WO-001", "LOCK-002"])
    monkeypatch.setattr("builtins.input", lambda prompt="": next(inputs))

    app.confirm_work_order_lockout()
    output = capsys.readouterr().out

    assert "cannot confirm lock-out from status closed" in output
    assert app.work_orders[0].lock_number == "LOCK-001"


def test_lifecycle_demo_runs_with_seeded_sample_data(capsys):
    app = cli.MaintenanceCLI()
    app.run_lifecycle_demo()
    output = capsys.readouterr().out

    for marker in (
        "Seeded data",
        "Assets: 40",
        "Request REQ-001: priority P1",
        "T-01 - Intake and priority",
        "T-02 - Technician dispatch",
        "T-03 - Lock-out safety",
        "T-08 - Parts consumption",
        "T-04 - Repair closure",
        "T-05 - Mean time to repair",
        "T-06 - Repeat failures",
        "T-07 - SLA monitoring",
        "Demo complete.",
    ):
        assert marker in output


def test_lifecycle_demo_does_not_save(monkeypatch, capsys):
    def fail_save(*args, **kwargs):
        raise AssertionError("the lifecycle demo must not save data")

    monkeypatch.setattr(cli.storage, "save_data", fail_save)

    app = cli.MaintenanceCLI()
    app.run_lifecycle_demo()

    assert "Demo complete." in capsys.readouterr().out
