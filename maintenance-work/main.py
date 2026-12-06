
from datetime import datetime

from intake.asset import Asset
from intake.request import BreakdownRequest
from intake.priority import calculate_priority

from workorders.work_order import WorkOrder
from workorders.dispatch import dispatch
from workorders.lifecycle import WorkOrderLifecycle, LockoutRequiredError
from workorders.lockout import (
    Equipment,
    ElectricalEquipment,
    MechanicalEquipment,
    HydraulicEquipment,
    confirm_lockout
)
from workorders.parts import PartIssue
from workorders.repair import (
    RepairRecord,
    RepairRecordError,
    validate_repair_record
)

from reports.mttr import calculate_mttr
from reports.repeats import RepeatFailureChecker
from sla.monitor import SLAMonitor

from scripts.seed import (
    load_technicians,
    load_parts_stock,
    get_current_shift
)


class InputValidationError(Exception):
    pass


def required_input(message):
    value = input(message).strip()

    if not value:
        raise InputValidationError("This field cannot be empty.")

    return value


def choice_input(message, choices):
    value = required_input(message).lower()

    if value not in choices:
        raise InputValidationError(
            "Invalid choice. Allowed values: " + ", ".join(choices)
        )

    return value


def integer_input(message, minimum=0):
    value = required_input(message)

    try:
        number = int(value)
    except ValueError:
        raise InputValidationError("Enter a valid whole number.")

    if number < minimum:
        raise InputValidationError(
            f"Value must be at least {minimum}."
        )

    return number


def main():

    print("\n==============================================")
    print(" BREAKDOWN & CORRECTIVE WORK ORDER MANAGEMENT")
    print("==============================================")

    repair_records = []
    closed_work_orders = set()
    parts_used = []
    parts_stock = load_parts_stock()

    try:
        # 1. ASSET DETAILS
        print("\n--- ASSET DETAILS ---")

        asset_id = required_input("Enter Asset ID: ")
        zone = required_input("Enter Zone (Z1/Z2): ").upper()

        criticality = choice_input(
            "Enter Criticality (A/B/C): ",
            ["a", "b", "c"]
        ).upper()

        energy_type = choice_input(
            "Enter Energy Type (electrical/mechanical/hydraulic/other): ",
            ["electrical", "mechanical", "hydraulic", "other"]
        )

        cause_codes = required_input(
            "Enter Cause Codes separated by commas: "
        )

        cause_codes = [code.strip() for code in cause_codes.split(",")]

        if any(not code for code in cause_codes):
            raise InputValidationError("Cause codes cannot be empty.")

        if len(set(cause_codes)) != len(cause_codes):
            raise InputValidationError("Duplicate cause codes are not allowed.")

        asset = Asset(
            asset_id,
            zone,
            criticality,
            [energy_type],
            cause_codes
        )

        # 2. BREAKDOWN DETAILS
        print("\n--- BREAKDOWN DETAILS ---")

        reported_by = required_input("Enter Reported By: ")
        symptom = required_input("Enter Breakdown Symptom: ")

        if len(symptom) > 500:
            raise InputValidationError(
                "Symptom cannot exceed 500 characters."
            )

        safety_impact = choice_input(
            "Enter Safety Impact (none/minor/major): ",
            ["none", "minor", "major"]
        )

        production_impact = choice_input(
            "Enter Production Impact (none/partial/line_down): ",
            ["none", "partial", "line_down"]
        )

        # 3. PRIORITY
        priority = calculate_priority(
            safety_impact,
            production_impact,
            criticality
        )

        print("\nCalculated Priority:", priority)

        # 4. BREAKDOWN REQUEST
        created_at = datetime.now()

        request = BreakdownRequest(
            "BR001",
            asset.asset_id,
            reported_by,
            symptom,
            safety_impact,
            production_impact,
            priority,
            created_at
        )

        print("\n--- BREAKDOWN REQUEST ---")

        for key, value in request.get_details().items():
            print(f"{key}: {value}")

        # 5. WORK ORDER
        work_order = WorkOrder(
            "WO001",
            request.request_id,
            asset.asset_id,
            "new",
            energy_type,
            None,
            False,
            None,
            None,
            None,
            None,
            None,
            priority=priority,
            created_at=created_at
        )

        lifecycle = WorkOrderLifecycle(work_order)

        # 6. LOAD TECHNICIANS FROM SEED
        technicians, open_work_orders = load_technicians()
        current_shift = get_current_shift()

        # 7. DISPATCH
        print("\n--- TECHNICIAN DISPATCH ---")

        selected_technician = dispatch(
            technicians,
            energy_type,
            zone,
            current_shift,
            priority,
            open_work_orders
        )

        if selected_technician is None:
            print("No eligible technician found.")
            print("Work order remains NEW.")
            return

        if not lifecycle.assign(selected_technician.tech_id):
            print("Technician assignment failed.")
            return

        print("Technician assigned:", selected_technician.tech_id)

        # 8. SLA CHECK
        print("\n--- SLA MONITOR ---")

        sla_monitor = SLAMonitor([work_order])
        notifications = list(sla_monitor.check_sla(datetime.now()))

        if notifications:
            for item, message in notifications:
                print(item.wo_id, message)
        else:
            print("No SLA notification is currently required.")

        # 9. LOTO
        print("\n--- SAFETY / LOTO CONFIRMATION ---")

        equipment_classes = {
            "electrical": ElectricalEquipment,
            "mechanical": MechanicalEquipment,
            "hydraulic": HydraulicEquipment
        }

        equipment_class = equipment_classes.get(energy_type, Equipment)
        equipment = equipment_class(asset)

        lock_number = None

        if equipment.requires_lockout():
            lock_number = required_input("Enter LOTO Lock Number: ")

        if not confirm_lockout(equipment, work_order, lock_number):
            print("LOTO confirmation failed. Work cannot start.")
            return

        print("Safety confirmation successful.")

        # 10. START WORK
        print("\n--- START WORK ---")

        if not lifecycle.start():
            print("Unable to start work order.")
            return

        work_order.started_at = datetime.now()
        print("Work order started successfully.")

        # 11. PARTS DETAILS - MULTIPLE PARTS
        print("\n--- PARTS DETAILS ---")

        while True:
            has_parts = choice_input(
                "Were parts used? (yes/no): ",
                ["yes", "no"]
            )

            if has_parts == "no":
                break

            part_no = required_input("Enter Part Number: ")

            if part_no not in parts_stock:
                raise InputValidationError("Part number not found in stock.")

            qty = integer_input("Enter Quantity: ", minimum=1)

            stock_item = parts_stock[part_no]

            if qty > stock_item["quantity"]:
                raise InputValidationError("Insufficient spare-parts stock.")

            unit_cost = stock_item["unit_cost"]

            part = PartIssue(
                f"PARTISSUE{len(parts_used) + 1:03d}",
                work_order.wo_id,
                part_no,
                qty,
                unit_cost
            )

            parts_stock[part_no]["quantity"] -= qty
            parts_used.append(part)

            print("Part recorded:", part_no)
            print("Part cost:", qty * unit_cost)
            print("Remaining stock:", parts_stock[part_no]["quantity"])

        total_parts_cost = sum(
            part.qty * part.unit_cost for part in parts_used
        )

        print("Total parts cost:", total_parts_cost)

        # 12. REPAIR DETAILS
        print("\n--- REPAIR DETAILS ---")

        cause_code = required_input("Enter Cause Code: ")

        action_taken = required_input("Enter Action Taken: ")

        downtime_min = integer_input(
            "Enter Downtime in Minutes: ",
            minimum=0
        )

        if priority in ("P1", "P2"):
            root_cause_text = required_input("Enter Root Cause: ")
        else:
            root_cause_text = input(
                "Enter Root Cause (optional): "
            ).strip()

        closed_by = required_input("Enter Closed By: ")

        repair_record = RepairRecord(
            work_order.wo_id,
            cause_code,
            action_taken,
            downtime_min,
            root_cause_text,
            closed_by,
            asset_id=asset.asset_id,
            created_at=created_at
        )

        # 13. VALIDATE REPAIR RECORD
        validate_repair_record(repair_record, asset, work_order.priority)
        print("Repair record validated successfully.")

        # 14. CHECK REPEAT BEFORE ADDING CURRENT RECORD
        print("\n--- REPEAT FAILURE CHECK ---")

        with RepeatFailureChecker(repair_records) as checker:
            is_repeat = checker.check_repeat(
                asset.asset_id,
                cause_code,
                datetime.now()
            )

        if is_repeat:
            print("Repeat failure detected.")
        else:
            print("No repeat failure detected.")

        # 15. COMPLETE AND CLOSE
        print("\n--- WORK ORDER CLOSURE ---")

        if not lifecycle.complete():
            print("Work order completion failed.")
            return

        work_order.completed_at = datetime.now()

        if not lifecycle.close(repair_record):
            print("Work order cannot close without a repair record.")
            return

        work_order.closed_at = datetime.now()

        repair_records.append(repair_record)
        closed_work_orders.add(work_order.wo_id)

        print("Work order completed and closed successfully.")

        # 16. MTTR
        print("\n--- MTTR REPORT ---")

        mttr = calculate_mttr(
            repair_records,
            closed_work_orders
        )

        print("MTTR:", mttr, "minutes")

        # 17. FINAL DETAILS
        print("\n--- FINAL WORK ORDER DETAILS ---")

        print("Work Order ID:", work_order.wo_id)
        print("Request ID:", work_order.request_id)
        print("Asset ID:", work_order.asset_id)
        print("Technician ID:", work_order.technician_id)
        print("Priority:", work_order.priority)
        print("Status:", work_order.status)
        print("Total Parts Cost:", total_parts_cost)

        print("\nApplication completed successfully.")

    except (
        InputValidationError,
        RepairRecordError,
        LockoutRequiredError,
        ValueError
    ) as error:
        print("\nApplication Error:", error)


if __name__ == "__main__":
    main()
