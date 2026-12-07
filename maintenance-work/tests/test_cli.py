from unittest.mock import patch

from datetime import datetime

from intake.request import Requests

from workorders.lifecycle import WorkOrder

import cli

def test_create_breakdown_request():
    with (
        patch.object(cli, "assets", []),
        patch.object(cli, "requests", []),
        patch.object(cli, "work_orders", []),
        patch.object(cli, "save_current_data") as save_mock,
        patch(
            "builtins.input",
            side_effect=[
                "A001",
                "ZONE-1",
                "B",
                "mechanical",
                "MOTOR_FAILURE",
                "mechanical",
                "Operator1",
                "Motor making noise",
                "none",
                "none"
            ]
        ),
        patch("builtins.print") as print_mock
    ):
        cli.create_breakdown_request()

        assert len(cli.assets) == 1
        assert len(cli.requests) == 1
        assert len(cli.work_orders) == 1

        assert cli.requests[0].priority == "P3"
        assert cli.work_orders[0].status == "new"

        save_mock.assert_called_once()
        print_mock.assert_any_call(
            "\nBreakdown Request Created Successfully!"
        )

def test_view_breakdown_requests():
    request = Requests(
        request_id="REQ001",
        asset_id="A001",
        reported_by="Operator1",
        symptom="Motor noise",
        safety_impact="none",
        production_impact="none",
        priority="P3",
        created_at=datetime(2026, 12, 3, 10, 0)
    )

    with (
        patch.object(cli, "requests", [request]),
        patch.object(cli, "work_orders", []),
        patch("builtins.print") as print_mock
    ):
        cli.view_breakdown_requests()

        print_mock.assert_any_call("\n Request ID:", "REQ001")
        print_mock.assert_any_call("Asset ID:", "A001")
        print_mock.assert_any_call("Reported By:", "Operator1")
        print_mock.assert_any_call("Symptom:", "Motor noise")
        print_mock.assert_any_call("Priority:", "P3")

def test_assign_technician():
    from workorders.dispatch import Technician
    from intake.request import Assets

    asset = Assets(
        asset_id="A001",
        zone="ZONE-1",
        criticality="B",
        energy_types=["mechanical"],
        cause_codes=["MOTOR_FAILURE"]
    )

    request = Requests(
        request_id="REQ001",
        asset_id="A001",
        reported_by="Operator1",
        symptom="Motor noise",
        safety_impact="none",
        production_impact="none",
        priority="P3",
        created_at=datetime(2026, 12, 3, 10, 0)
    )

    work_order = WorkOrder(
        wo_id="WO001",
        request_id="REQ001",
        asset_id="A001",
        status="new",
        skill_required="mechanical",
        technician_id=None,
        lock_out_confirmed=False,
        lock_number=None,
        due_by=datetime(2026, 12, 3, 18, 0),
        started_at=None,
        completed_at=None,
        closed_at=None
    )

    technician = Technician(
        tech_id="TECH001",
        skills=["mechanical"],
        zone="ZONE-1",
        shift="A",
        on_call=False,
        absent=False
    )

    with (
        patch.object(cli, "assets", [asset]),
        patch.object(cli, "requests", [request]),
        patch.object(cli, "work_orders", [work_order]),
        patch.object(cli, "technicians", [technician]),
        patch.object(cli, "save_current_data") as save_mock,
        patch("builtins.input", side_effect=["WO001", "A"]),
        patch("builtins.print") as print_mock
    ):
        cli.assign_technician()
        assert work_order.status == "assigned"
        assert work_order.technician_id == "TECH001"
        save_mock.assert_called_once()
        print_mock.assert_any_call("\nTechnician Assigned Successfully!")

def test_confirm_work_order_lockout():
    work_order = WorkOrder(
        wo_id="WO001",
        request_id="REQ001",
        asset_id="A001",
        status="assigned",
        skill_required="mechanical",
        technician_id="TECH001",
        lock_out_confirmed=False,
        lock_number=None,
        due_by=datetime(2026, 12, 3, 18, 0),
        started_at=None,
        completed_at=None,
        closed_at=None
    )

    from intake.request import Assets
    asset = Assets("A001", "ZONE-1", "B", ["mechanical"], ["MOTOR_FAILURE"])

    with (
        patch.object(cli, "assets", [asset]),
        patch.object(cli, "work_orders", [work_order]),
        patch.object(cli, "save_current_data") as save_mock,
        patch("builtins.input", side_effect=["WO001", "LOCK-101"]),
        patch("builtins.print") as print_mock
    ):
        cli.confirm_work_order_lockout()
        assert work_order.lock_out_confirmed is True
        assert work_order.lock_number == "LOCK-101"
        save_mock.assert_called_once()
        print_mock.assert_any_call("\nLock-out Confirmed Successfully!")

def test_close_work_order():
    from intake.request import Assets

    asset = Assets(
        asset_id="A001",
        zone="ZONE-1",
        criticality="B",
        energy_types=["mechanical"],
        cause_codes=["MOTOR_FAILURE"]
    )

    request = Requests(
        request_id="REQ001",
        asset_id="A001",
        reported_by="Operator1",
        symptom="Motor noise",
        safety_impact="none",
        production_impact="none",
        priority="P3",
        created_at=datetime(2026, 12, 3, 10, 0)
    )

    work_order = WorkOrder(
        wo_id="WO001",
        request_id="REQ001",
        asset_id="A001",
        status="completed",
        skill_required="mechanical",
        technician_id="TECH001",
        lock_out_confirmed=True,
        lock_number="LOCK-101",
        due_by=datetime(2026, 12, 3, 18, 0),
        started_at=datetime(2026, 12, 3, 10, 0),
        completed_at=datetime(2026, 12, 3, 11, 0),
        closed_at=None
    )

    with (
        patch.object(cli, "assets", [asset]),
        patch.object(cli, "requests", [request]),
        patch.object(cli, "work_orders", [work_order]),
        patch.object(cli, "repair_records", []),
        patch.object(cli, "save_current_data") as save_mock,
        patch(
            "builtins.input",
            side_effect=[
                "WO001",
                "MOTOR_FAILURE",
                "Motor bearing replaced",
                "60",
                "",
                "TECH001"
            ]
        ),
        patch("builtins.print") as print_mock
    ):
        cli.close_work_order()

        assert work_order.status == "closed"
        assert work_order.closed_at is not None
        assert len(cli.repair_records) == 1
        assert cli.repair_records[0].downtime_min == 60
        save_mock.assert_called_once()
        print_mock.assert_any_call("\nWork Order Closed Successfully!")

def test_check_work_order_sla():
    request = Requests(
        request_id="REQ001",
        asset_id="A001",
        reported_by="Operator1",
        symptom="Motor failure",
        safety_impact="major",
        production_impact="none",
        priority="P1",
        created_at=datetime(2026, 12, 3, 10, 0)
    )

    work_order = WorkOrder(
        wo_id="WO001",
        request_id="REQ001",
        asset_id="A001",
        status="new",
        skill_required="mechanical",
        technician_id=None,
        lock_out_confirmed=False,
        lock_number=None,
        due_by=datetime(2026, 12, 3, 10, 30),
        started_at=None,
        completed_at=None,
        closed_at=None
    )

    with (
        patch.object(cli, "requests", [request]),
        patch.object(cli, "work_orders", [work_order]),
        patch("cli.datetime") as datetime_mock,
        patch("builtins.input", return_value="WO001"),
        patch("builtins.print") as print_mock
    ):
        datetime_mock.now.return_value = datetime(2026, 12, 3, 10, 35)

        cli.check_work_order_sla()

        print_mock.assert_any_call(
            "Notify maintenance supervisor: P1 work order WO001 was not started within 30 minutes"
        )

