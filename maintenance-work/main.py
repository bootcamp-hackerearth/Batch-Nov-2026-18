
from datetime import datetime

from intake.asset import Asset
from intake.request import BreakdownRequest
from intake.priority import calculate_priority

from workorders.work_order import WorkOrder
from workorders.technician import Technician
from workorders.dispatch import dispatch
from workorders.lifecycle import WorkOrderLifecycle
from workorders.lockout import (
    Equipment,
    ElectricalEquipment,
    MechanicalEquipment,
    HydraulicEquipment,
    confirm_lockout
)
from workorders.parts import PartIssue
from workorders.repair import RepairRecord, validate_repair_record

from reports.mttr import calculate_mttr
from reports.repeats import RepeatFailureChecker
from sla.monitor import SLAMonitor


def main():

    print("\n==============================================")
    print(" BREAKDOWN & CORRECTIVE WORK ORDER MANAGEMENT")
    print("==============================================")

    # Store records for reporting
    repair_records = []
    closed_work_orders = set()

    # 1. ASSET DETAILS
    print("\n--- ASSET DETAILS ---")

    asset_id = input("Enter Asset ID: ")
    zone = input("Enter Zone: ")
    criticality = input("Enter Criticality (A/B/C): ").upper()
    energy_type = input(
        "Enter Energy Type (electrical/mechanical/hydraulic/other): "
    ).lower()

    cause_codes = input(
        "Enter cause codes separated by commas: "
    ).split(",")

    cause_codes = [code.strip() for code in cause_codes]

    asset = Asset(
        asset_id,
        zone,
        criticality,
        [energy_type],
        cause_codes
    )

    # 2. BREAKDOWN DETAILS
    print("\n--- BREAKDOWN DETAILS ---")

    reported_by = input("Enter Reported By: ")
    symptom = input("Enter Breakdown Symptom: ")

    safety_impact = input(
        "Enter Safety Impact (none/minor/major): "
    ).lower()

    production_impact = input(
        "Enter Production Impact (none/partial/line_down): "
    ).lower()

    # 3. PRIORITY CALCULATION
    priority = calculate_priority(
        safety_impact,
        production_impact,
        criticality
    )

    print("\nCalculated Priority:", priority)

    # 4. CREATE BREAKDOWN REQUEST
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

    # 5. CREATE WORK ORDER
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

    # 6. TECHNICIAN DETAILS
    technicians = [
        Technician("TECH001", ["electrical"], "Z1", "day", True),
        Technician("TECH002", ["mechanical"], "Z1", "day", False),
        Technician("TECH003", ["hydraulic"], "Z2", "night", True),
    ]

    open_work_orders = {
        "TECH001": 1,
        "TECH002": 0,
        "TECH003": 2
    }

    # 7. AUTOMATIC TECHNICIAN DISPATCH
    print("\n--- TECHNICIAN DISPATCH ---")

    selected_technician = dispatch(
        technicians,
        energy_type,
        zone,
        "day",
        priority,
        open_work_orders
    )

    lifecycle = WorkOrderLifecycle(work_order)

    if selected_technician is None:
        print("No eligible technician found.")
        print("Work order remains NEW.")
        return

    if lifecycle.assign(selected_technician.tech_id):
        print("Technician assigned:", selected_technician.tech_id)
    else:
        print("Technician assignment failed.")
        return

    # 8. SLA CHECK
    print("\n--- SLA MONITOR ---")

    sla_monitor = SLAMonitor([work_order])

    notifications = list(sla_monitor.check_sla(datetime.now()))

    if notifications:
        for item, message in notifications:
            print(item.wo_id, message)
    else:
        print("No SLA notification is currently required.")

    # 9. LOTO CONFIRMATION
    print("\n--- SAFETY / LOTO CONFIRMATION ---")

    equipment_classes = {
        "electrical": ElectricalEquipment,
        "mechanical": MechanicalEquipment,
        "hydraulic": HydraulicEquipment
    }

    equipment_class = equipment_classes.get(
        energy_type,
        Equipment
    )

    equipment = equipment_class(asset)

    lock_number = None

    if equipment.requires_lockout():
        lock_number = input("Enter LOTO Lock Number: ")

    if not confirm_lockout(equipment, work_order, lock_number):
        print("LOTO confirmation failed. Work cannot start.")
        return

    print("Safety confirmation successful.")

    # 10. START WORK ORDER
    print("\n--- START WORK ---")

    if lifecycle.start():
        work_order.started_at = datetime.now()
        print("Work order started successfully.")
    else:
        print("Unable to start work order.")
        return

    # 11. PARTS DETAILS
    print("\n--- PARTS DETAILS ---")

    has_parts = input("Were parts used? (yes/no): ").lower()

    if has_parts == "yes":
        part_no = input("Enter Part Number: ")
        qty = int(input("Enter Quantity: "))
        unit_cost = float(input("Enter Unit Cost: "))

        part = PartIssue(
            "PART001",
            work_order.wo_id,
            part_no,
            qty,
            unit_cost
        )

        print("Part recorded:", part.part_no)

    # 12. REPAIR DETAILS
    print("\n--- REPAIR DETAILS ---")

    cause_code = input("Enter Cause Code: ")
    action_taken = input("Enter Action Taken: ")
    downtime_min = int(input("Enter Downtime in Minutes: "))

    root_cause_text = input("Enter Root Cause: ")

    if priority in ("P1", "P2") and not root_cause_text.strip():
        print("Root cause is required for P1 and P2.")
        return

    closed_by = input("Enter Closed By: ")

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
    try:
        validate_repair_record(repair_record, asset)
        print("Repair record validated successfully.")

    except Exception as error:
        print("Repair validation failed:", error)
        return

    # 14. COMPLETE AND CLOSE WORK ORDER
    print("\n--- WORK ORDER CLOSURE ---")

    if lifecycle.complete():
        work_order.completed_at = datetime.now()
        print("Work order completed.")

    if lifecycle.close():
        work_order.closed_at = datetime.now()
        print("Work order closed.")

    repair_records.append(repair_record)
    closed_work_orders.add(work_order.wo_id)

    # 15. MTTR REPORT
    print("\n--- MTTR REPORT ---")

    mttr = calculate_mttr(
        repair_records,
        closed_work_orders
    )

    print("MTTR:", mttr, "minutes")

    # 16. REPEAT FAILURE CHECK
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

    # 17. FINAL WORK ORDER DETAILS
    print("\n--- FINAL WORK ORDER DETAILS ---")

    print("Work Order ID:", work_order.wo_id)
    print("Request ID:", work_order.request_id)
    print("Asset ID:", work_order.asset_id)
    print("Technician ID:", work_order.technician_id)
    print("Priority:", work_order.priority)
    print("Status:", work_order.status)

    print("\nApplication completed successfully.")


if __name__ == "__main__":
    main()
