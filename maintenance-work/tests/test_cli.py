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


def test_create_breakdown_request_invalid_input():
    with (
        patch.object(cli, "assets", []),
        patch.object(cli, "requests", []),
        patch.object(cli, "work_orders", []),
        patch(
            "builtins.input",
            side_effect=[
                "A002",
                "ZONE-1",
                "B",
                "mechanical",
                "MOTOR_FAILURE",
                "mechanical",
                "Operator1",
                "Motor making noise",
                "invalid",
                "none",
                "none"
            ]
        ),
        patch("builtins.print") as print_mock
    ):
        cli.create_breakdown_request()

        assert len(cli.requests) == 1
        assert len(cli.work_orders) == 1

        print_mock.assert_any_call(
            "Invalid safety impact. Choose none, minor, or major."
        )


def test_main_exit():
    with (
        patch("builtins.input", return_value="0"),
        patch("builtins.print") as print_mock
    ):
        cli.main()

        print_mock.assert_any_call(
            "Thank you for using MFG-CP-06!"
        )


def test_main_invalid_choice():
    with (
        patch("builtins.input", side_effect=["99", "0"]),
        patch("builtins.print") as print_mock
    ):
        cli.main()

        print_mock.assert_any_call(
            "This feature is not implemented yet."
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
        patch("builtins.print") as print_mock
    ):
        cli.view_breakdown_requests()

        print_mock.assert_any_call("\nRequest ID:", "REQ001")
        print_mock.assert_any_call("Priority:", "P3")


def test_view_breakdown_requests_empty():
    with (
        patch.object(cli, "requests", []),
        patch("builtins.print") as print_mock
    ):
        cli.view_breakdown_requests()

        print_mock.assert_any_call("No breakdown requests found.")


def test_view_work_orders():
    work_order = WorkOrder(
        wo_id="WO001",
        request_id="REQ001",
        asset_id="A001",
        status="assigned",
        skill_required="mechanical",
        technician_id="TECH001",
        lock_out_confirmed=True,
        lock_number="LOCK-101",
        due_by=datetime(2026, 12, 4, 10, 0),
        started_at=None,
        completed_at=None,
        closed_at=None
    )

    with (
        patch.object(cli, "work_orders", [work_order]),
        patch("builtins.print") as print_mock
    ):
        cli.view_work_orders()

        print_mock.assert_any_call("\nWork Order ID:", "WO001")
        print_mock.assert_any_call("Status:", "assigned")


def test_view_work_orders_empty():
    with (
        patch.object(cli, "work_orders", []),
        patch("builtins.print") as print_mock
    ):
        cli.view_work_orders()

        print_mock.assert_any_call("No work orders found.")


def test_register_technician():
    with (
        patch.object(cli, "technicians", []),
        patch.object(cli, "save_current_data") as save_mock,
        patch(
            "builtins.input",
            side_effect=[
                "TECH002",
                "mechanical,electrical",
                "ZONE-1",
                "A",
                "yes",
                "no"
            ]
        ),
        patch("builtins.print") as print_mock
    ):
        cli.register_technician()

        assert len(cli.technicians) == 1
        assert cli.technicians[0].tech_id == "TECH002"
        assert cli.technicians[0].skills == [
            "mechanical",
            "electrical"
        ]
        assert cli.technicians[0].on_call is True
        assert cli.technicians[0].absent is False

        save_mock.assert_called_once()

        print_mock.assert_any_call(
            "\nTechnician Registered Successfully!"
        )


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


def test_assign_technician_not_available():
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

    with (
        patch.object(cli, "assets", [asset]),
        patch.object(cli, "requests", [request]),
        patch.object(cli, "work_orders", [work_order]),
        patch.object(cli, "technicians", []),
        patch.object(cli, "save_current_data") as save_mock,
        patch("builtins.input", side_effect=["WO001", "A"]),
        patch("builtins.print") as print_mock
    ):
        cli.assign_technician()

        assert work_order.status == "new"
        assert work_order.technician_id is None

        save_mock.assert_not_called()

        print_mock.assert_any_call(
            "No suitable technician available."
        )

        print_mock.assert_any_call(
            "Notify maintenance supervisor: "
            "No technician available for Work Order WO001"
        )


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

    with (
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


def test_start_work_order():
    from intake.request import Assets

    asset = Assets(
        asset_id="A001",
        zone="ZONE-1",
        criticality="B",
        energy_types=["mechanical"],
        cause_codes=["MOTOR_FAILURE"]
    )

    work_order = WorkOrder(
        wo_id="WO001",
        request_id="REQ001",
        asset_id="A001",
        status="assigned",
        skill_required="mechanical",
        technician_id="TECH001",
        lock_out_confirmed=True,
        lock_number="LOCK-101",
        due_by=datetime(2026, 12, 3, 18, 0),
        started_at=None,
        completed_at=None,
        closed_at=None
    )

    with (
        patch.object(cli, "assets", [asset]),
        patch.object(cli, "work_orders", [work_order]),
        patch.object(cli, "save_current_data") as save_mock,
        patch("builtins.input", return_value="WO001"),
        patch("builtins.print") as print_mock
    ):
        cli.start_work_order()

        assert work_order.status == "in_progress"
        assert work_order.started_at is not None
        save_mock.assert_called_once()
        print_mock.assert_any_call("\nWork Order Started Successfully!")


def test_request_work_order_parts():
    work_order = WorkOrder(
        wo_id="WO001",
        request_id="REQ001",
        asset_id="A001",
        status="in_progress",
        skill_required="mechanical",
        technician_id="TECH001",
        lock_out_confirmed=True,
        lock_number="LOCK-101",
        due_by=datetime(2026, 12, 3, 18, 0),
        started_at=datetime(2026, 12, 3, 10, 0),
        completed_at=None,
        closed_at=None
    )

    with (
        patch.object(cli, "work_orders", [work_order]),
        patch.object(cli, "part_issues", []),
        patch.object(cli, "spare_stock", {"MOTOR-BEARING": 10}),
        patch.object(cli, "save_current_data") as save_mock,
        patch(
            "builtins.input",
            side_effect=["WO001", "MOTOR-BEARING", "2", "500"]
        ),
        patch("builtins.print") as print_mock
    ):
        cli.request_work_order_parts()

        assert work_order.status == "waiting_parts"
        assert len(cli.part_issues) == 1
        assert cli.part_issues[0].part_no == "MOTOR-BEARING"
        assert cli.part_issues[0].qty == 2
        save_mock.assert_called_once()
        print_mock.assert_any_call("\nParts Requested Successfully!")


def test_resume_work_order():
    work_order = WorkOrder(
        wo_id="WO001",
        request_id="REQ001",
        asset_id="A001",
        status="waiting_parts",
        skill_required="mechanical",
        technician_id="TECH001",
        lock_out_confirmed=True,
        lock_number="LOCK-101",
        due_by=datetime(2026, 12, 3, 18, 0),
        started_at=datetime(2026, 12, 3, 10, 0),
        completed_at=None,
        closed_at=None
    )

    with (
        patch.object(cli, "work_orders", [work_order]),
        patch.object(cli, "save_current_data") as save_mock,
        patch("builtins.input", return_value="WO001"),
        patch("builtins.print") as print_mock
    ):
        cli.resume_work_order()

        assert work_order.status == "in_progress"
        save_mock.assert_called_once()
        print_mock.assert_any_call("\nWork Order Resumed Successfully!")


def test_complete_work_order():
    work_order = WorkOrder(
        wo_id="WO001",
        request_id="REQ001",
        asset_id="A001",
        status="in_progress",
        skill_required="mechanical",
        technician_id="TECH001",
        lock_out_confirmed=True,
        lock_number="LOCK-101",
        due_by=datetime(2026, 12, 3, 18, 0),
        started_at=datetime(2026, 12, 3, 10, 0),
        completed_at=None,
        closed_at=None
    )

    with (
        patch.object(cli, "work_orders", [work_order]),
        patch.object(cli, "save_current_data") as save_mock,
        patch("builtins.input", return_value="WO001"),
        patch("builtins.print") as print_mock
    ):
        cli.complete_work_order()

        assert work_order.status == "completed"
        assert work_order.completed_at is not None
        save_mock.assert_called_once()
        print_mock.assert_any_call("\nWork Order Completed Successfully!")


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


def test_view_mttr_report():
    from workorders.repair import RepairRecord

    work_order = WorkOrder(
        wo_id="WO001",
        request_id="REQ001",
        asset_id="A001",
        status="closed",
        skill_required="mechanical",
        technician_id="TECH001",
        lock_out_confirmed=True,
        lock_number="LOCK-101",
        due_by=datetime(2026, 12, 3, 18, 0),
        started_at=datetime(2026, 12, 3, 10, 0),
        completed_at=datetime(2026, 12, 3, 11, 0),
        closed_at=datetime(2026, 12, 3, 12, 0)
    )

    repair_record = RepairRecord(
        wo_id="WO001",
        cause_code="MOTOR_FAILURE",
        action_taken="Motor bearing replaced",
        downtime_min=60,
        root_cause_text=None,
        closed_by="TECH001"
    )

    with (
        patch.object(cli, "work_orders", [work_order]),
        patch.object(cli, "repair_records", [repair_record]),
        patch("builtins.input",side_effect=["", "", ""]),
        patch("builtins.print") as print_mock
    ):
        cli.view_mttr_report()

        print_mock.assert_any_call("\nTotal Closed Work Orders:", 1)
        print_mock.assert_any_call("Average Downtime (MTTR):", 60.0, "minutes")


def test_view_repeat_failure_report():
    from intake.request import Assets
    from workorders.repair import RepairRecord

    request1 = Requests(
        request_id="REQ001",
        asset_id="A001",
        reported_by="Operator1",
        symptom="Motor noise",
        safety_impact="none",
        production_impact="none",
        priority="P3",
        created_at=datetime(2026, 12, 1, 10, 0)
    )

    request2 = Requests(
        request_id="REQ002",
        asset_id="A001",
        reported_by="Operator2",
        symptom="Motor noise again",
        safety_impact="none",
        production_impact="none",
        priority="P3",
        created_at=datetime(2026, 12, 3, 10, 0)
    )

    work_order1 = WorkOrder(
        wo_id="WO001",
        request_id="REQ001",
        asset_id="A001",
        status="closed",
        skill_required="mechanical",
        technician_id="TECH001",
        lock_out_confirmed=True,
        lock_number="LOCK-101",
        due_by=datetime(2026, 12, 1, 18, 0),
        started_at=None,
        completed_at=None,
        closed_at=datetime(2026, 12, 1, 12, 0)
    )

    work_order2 = WorkOrder(
        wo_id="WO002",
        request_id="REQ002",
        asset_id="A001",
        status="closed",
        skill_required="mechanical",
        technician_id="TECH001",
        lock_out_confirmed=True,
        lock_number="LOCK-102",
        due_by=datetime(2026, 12, 3, 18, 0),
        started_at=None,
        completed_at=None,
        closed_at=datetime(2026, 12, 3, 12, 0)
    )

    repair_records = [
        RepairRecord(
            wo_id="WO001",
            cause_code="MOTOR_FAILURE",
            action_taken="Bearing replaced",
            downtime_min=60,
            root_cause_text=None,
            closed_by="TECH001"
        ),
        RepairRecord(
            wo_id="WO002",
            cause_code="MOTOR_FAILURE",
            action_taken="Bearing replaced again",
            downtime_min=90,
            root_cause_text=None,
            closed_by="TECH001"
        )
    ]

    with (
        patch.object(cli, "requests", [request1, request2]),
        patch.object(cli, "work_orders", [work_order1, work_order2]),
        patch.object(cli, "repair_records", repair_records),
        patch("builtins.print") as print_mock
    ):
        cli.view_repeat_failure_report()

        print_mock.assert_any_call("\nAsset ID:", "A001")
        print_mock.assert_any_call("Cause Code:", "MOTOR_FAILURE")
        print_mock.assert_any_call("Related Work Orders:", "WO001, WO002")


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


def test_check_sla_work_order_not_found():
    with (
        patch.object(cli, "work_orders", []),
        patch("builtins.input", return_value="WO999"),
        patch("builtins.print") as print_mock
    ):
        cli.check_work_order_sla()

        print_mock.assert_any_call(
            "No work orders available. Create a breakdown request first."
        )


def test_check_sla_request_not_found():
    work_order = WorkOrder(
        wo_id="WO001",
        request_id="REQ999",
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

    with (
        patch.object(cli, "work_orders", [work_order]),
        patch.object(cli, "requests", []),
        patch("builtins.input", return_value="WO001"),
        patch("builtins.print") as print_mock
    ):
        cli.check_work_order_sla()

        print_mock.assert_any_call("Breakdown request not found.")


def test_check_sla_no_breach():
    request = Requests(
        request_id="REQ001",
        asset_id="A001",
        reported_by="Operator1",
        symptom="Motor noise",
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
        datetime_mock.now.return_value = datetime(2026, 12, 3, 10, 15)

        cli.check_work_order_sla()

        print_mock.assert_any_call("\nNo SLA Breach.")


def test_add_spare_stock_new_part():
    with (
        patch.object(cli, "spare_stock", {}),
        patch.object(cli, "save_current_data") as save_mock,
        patch(
            "builtins.input",
            side_effect=["MOTOR-BEARING", "10"]
        ),
        patch("builtins.print") as print_mock
    ):
        cli.add_spare_stock()

        assert cli.spare_stock["MOTOR-BEARING"] == 10
        save_mock.assert_called_once()
        print_mock.assert_any_call(
            "Spare Stock Added Successfully!"
        )


def test_add_spare_stock_existing_part():
    with (
        patch.object(cli, "spare_stock", {"MOTOR-BEARING": 10}),
        patch.object(cli, "save_current_data"),
        patch(
            "builtins.input",
            side_effect=["MOTOR-BEARING", "5"]
        ),
        patch("builtins.print")
    ):
        cli.add_spare_stock()

        assert cli.spare_stock["MOTOR-BEARING"] == 15

def test_add_spare_stock_invalid_quantity():
    with (
        patch.object(cli, "spare_stock", {}),
        patch(
            "builtins.input",
            side_effect=["MOTOR-BEARING", "0", "10"]
        ),
        patch("builtins.print") as print_mock
    ):
        cli.add_spare_stock()

        assert cli.spare_stock["MOTOR-BEARING"] == 10

        print_mock.assert_any_call(
            "Please enter a whole number greater than 0."
        )

        print_mock.assert_any_call(
            "Spare Stock Added Successfully!"
        )

def test_view_spare_stock():
    with (
        patch.object(
            cli,
            "spare_stock",
            {"MOTOR-BEARING": 10}
        ),
        patch("builtins.print") as print_mock
    ):
        cli.view_spare_stock()

        print_mock.assert_any_call(
            "Part Number:", "MOTOR-BEARING",
            "| Quantity:", 10
        )


def test_main_spare_stock_options():
    with (
        patch(
            "builtins.input",
            side_effect=["15", "16", "0"]
        ),
        patch.object(cli, "add_spare_stock") as add_mock,
        patch.object(cli, "view_spare_stock") as view_mock,
        patch("builtins.print")
    ):
        cli.main()

        add_mock.assert_called_once()
        view_mock.assert_called_once()