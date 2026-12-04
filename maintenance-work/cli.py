from datetime import datetime

from storage import save_data, load_data, load_spare_stock

from intake.request import Assets, Requests
from intake.priority import calculate_priority, calculate_due_by
from workorders.lifecycle import WorkOrder
from workorders.dispatch import Technician, dispatch_technician
from workorders.lockout import confirm_lockout
from workorders.parts import PartIssue, issue_part, work_order_parts_cost
from workorders.repair import RepairRecord
from reports.mttr import calculate_mttr, calculate_mttr_report
from reports.repeats import find_repeat_failures
from sla.monitor import check_sla


(
    assets,
    requests,
    work_orders,
    technicians,
    part_issues,
    repair_records
) = load_data()

spare_stock = load_spare_stock()


def save_current_data():
    save_data(
        assets,
        requests,
        work_orders,
        technicians,
        part_issues,
        repair_records,
        spare_stock=spare_stock
    )


def create_breakdown_request():

    print("\n--- Create Breakdown Request ---")

    asset_id = input("Enter Asset ID: ")
    zone = input("Enter Asset Zone: ")
    criticality = input("Enter Criticality (A/B/C): ").upper()

    energy_types = input(
        "Enter Energy Types (comma separated): "
    ).lower().split(",")

    cause_codes = input(
        "Enter Cause Codes (comma separated): "
    ).split(",")

    skill_required = input(
    "Enter Required Skill (electrical/mechanical/hydraulic/instrumentation): "
    ).lower()
    reported_by = input("Enter Reported By: ")
    symptom = input("Enter Symptom: ")

    safety_impact = input(
        "Enter Safety Impact (none/minor/major): "
    ).lower()

    production_impact = input(
        "Enter Production Impact (none/partial/line_down): "
    ).lower()

    try:
        asset = Assets(
            asset_id=asset_id,
            zone=zone,
            criticality=criticality,
            energy_types=[item.strip() for item in energy_types],
            cause_codes=[item.strip() for item in cause_codes]
        )

        priority = calculate_priority(
            safety_impact,
            production_impact,
            asset.criticality
        )

        created_at = datetime.now()

        due_by = calculate_due_by(priority, created_at)

        request = Requests(
            request_id=f"REQ{len(requests) + 1:03}",
            asset_id=asset.asset_id,
            reported_by=reported_by,
            symptom=symptom,
            safety_impact=safety_impact,
            production_impact=production_impact,
            priority=priority,
            created_at=created_at
        )

        assets.append(asset)
        requests.append(request)

        work_order = WorkOrder(
            wo_id=f"WO{len(work_orders) + 1:03}",
            request_id=request.request_id,
            asset_id=asset.asset_id,
            status="new",
            skill_required=skill_required,
            technician_id=None,
            lock_out_confirmed=False,
            lock_number=None,
            due_by=due_by,
            started_at=None,
            completed_at=None,
            closed_at=None
        )

        work_orders.append(work_order)
        save_current_data()

        print("\nBreakdown Request Created Successfully!")
        print("Request ID:", request.request_id)
        print("Work Order ID:", work_order.wo_id)
        print("Work Order Status:", work_order.status)
        print("Asset ID:", request.asset_id)
        print("Priority:", request.priority)
        print("Created At:", request.created_at)
        print("Response Deadline:", due_by)

    except ValueError as error:
        print("Error:", error)

def view_breakdown_requests():

    print("\n--- Breakdown Requests ---")

    if not requests:
        print("No breakdown requests found.")
        return

    for request in requests:
        print("\nRequest ID:", request.request_id)
        print("Asset ID:", request.asset_id)
        print("Reported By:", request.reported_by)
        print("Symptom:", request.symptom)
        print("Safety Impact:", request.safety_impact)
        print("Production Impact:", request.production_impact)
        print("Priority:", request.priority)
        print("Created At:", request.created_at)

def view_work_orders():

    print("\n--- Work Orders ---")

    if not work_orders:
        print("No work orders found.")
        return

    for work_order in work_orders:
        print("\nWork Order ID:", work_order.wo_id)
        print("Request ID:", work_order.request_id)
        print("Asset ID:", work_order.asset_id)
        print("Status:", work_order.status)
        print("Required Skill:", work_order.skill_required)
        print("Technician ID:", work_order.technician_id)
        print("Due By:", work_order.due_by)

def register_technician():

    print("\n--- Register Technician ---")

    tech_id = input("Enter Technician ID: ")

    skills = input(
        "Enter Skills (comma separated): "
    ).lower().split(",")

    zone = input("Enter Technician Zone: ").lower()

    shift = input("Enter Shift (A/B/C): ").upper()

    on_call = input("Is On-call? (yes/no): ").lower() == "yes"

    absent = input("Is Absent? (yes/no): ").lower() == "yes"

    technician = Technician(
        tech_id=tech_id,
        skills=[skill.strip() for skill in skills],
        zone=zone,
        shift=shift,
        on_call=on_call,
        absent=absent
    )

    technicians.append(technician)
    save_current_data()

    print("\nTechnician Registered Successfully!")
    print("Technician ID:", technician.tech_id)

def assign_technician():

    print("\n--- Assign Technician ---")

    wo_id = input("Enter Work Order ID: ").strip().upper()
    print("Available Work Order IDs:", [item.wo_id for item in work_orders])
    current_shift = input("Enter Current Shift (A/B/C): ").upper()

    work_order = None

    for item in work_orders:
        if item.wo_id == wo_id:
            work_order = item
            break

    if work_order is None:
        print("Work Order not found.")
        return

    request = None
    for item in requests:
        if item.request_id == work_order.request_id:
            request = item
            break

    asset = None
    for item in assets:
        if item.asset_id == work_order.asset_id:
            asset = item
            break

    if request is None or asset is None:
        print("Request or Asset details not found.")
        return

    open_work_orders = {}

    for technician in technicians:
        open_work_orders[technician.tech_id] = sum(
            1 for item in work_orders
            if item.technician_id == technician.tech_id
            and item.status != "closed"
        )

    selected_technician = dispatch_technician(
        technicians,
        work_order.skill_required,
        current_shift,
        asset.zone,
        request.priority,
        open_work_orders
    )

    if selected_technician is None:
        print("No suitable technician available.")
        print("Work Order Status:", work_order.status)
        print(
            "Notify maintenance supervisor: "
            f"No technician available for Work Order {work_order.wo_id}"
        )
        return

    try:
        work_order.assign(selected_technician.tech_id)
        save_current_data()

        print("\nTechnician Assigned Successfully!")
        print("Work Order ID:", work_order.wo_id)
        print("Technician ID:", selected_technician.tech_id)
        print("Work Order Status:", work_order.status)

    except ValueError as error:
        print("Error:", error)

def confirm_work_order_lockout():

    print("\n--- Confirm Lock-out ---")

    wo_id = input("Enter Work Order ID: ").strip().upper()

    work_order = None

    for item in work_orders:
        if item.wo_id == wo_id:
            work_order = item
            break

    if work_order is None:
        print("Work Order not found.")
        return

    lock_number = input("Enter Lock Number: ")

    try:
        confirm_lockout(work_order, lock_number)
        save_current_data()

        print("\nLock-out Confirmed Successfully!")
        print("Work Order ID:", work_order.wo_id)
        print("Lock Number:", work_order.lock_number)
        print("Lock-out Confirmed:", work_order.lock_out_confirmed)

    except ValueError as error:
        print("Error:", error)

def start_work_order():

    print("\n--- Start Work Order ---")

    wo_id = input("Enter Work Order ID: ").strip().upper()

    work_order = None

    for item in work_orders:
        if item.wo_id == wo_id:
            work_order = item
            break

    if work_order is None:
        print("Work Order not found.")
        return

    asset = None

    for item in assets:
        if item.asset_id == work_order.asset_id:
            asset = item
            break

    if asset is None:
        print("Asset not found.")
        return

    try:
        work_order.start(asset.energy_types)
        save_current_data()

        print("\nWork Order Started Successfully!")
        print("Work Order ID:", work_order.wo_id)
        print("Work Order Status:", work_order.status)
        print("Started At:", work_order.started_at)

    except ValueError as error:
        print("Error:", error)

def request_work_order_parts():

    print("\n--- Request Parts ---")

    wo_id = input("Enter Work Order ID: ").strip().upper()

    work_order = None

    for item in work_orders:
        if item.wo_id == wo_id:
            work_order = item
            break

    if work_order is None:
        print("Work Order not found.")
        return

    if work_order.status not in ["in_progress", "waiting_parts"]:
        print("Parts can only be requested for in-progress or waiting-parts work orders.")
        return

    try:
        part_no = input("Enter Part Number: ").strip().upper()
        qty = int(input("Enter Quantity: "))
        unit_cost = float(input("Enter Unit Cost: "))

        # Check stock and record the part issue
        part_issue = issue_part(
            spare_stock,
            part_issues,
            work_order.wo_id,
            part_no,
            qty,
            unit_cost
        )

        # Change status only for the first parts request
        if work_order.status == "in_progress":
            work_order.request_parts()

        save_current_data()

        part_cost = qty * unit_cost
        total_cost = work_order_parts_cost(
            part_issues,
            work_order.wo_id
        )

        print("\nParts Requested Successfully!")
        print("Part Issue ID:", part_issue.id)
        print("Work Order ID:", part_issue.wo_id)
        print("Part Number:", part_issue.part_no)
        print("Quantity:", part_issue.qty)
        print("Unit Cost:", part_issue.unit_cost)
        print("Part Cost:", part_cost)
        print("Total Parts Cost:", total_cost)
        print("Remaining Stock:", spare_stock[part_no])
        print("Work Order Status:", work_order.status)

    except ValueError as error:
        print("Error:", error)

def resume_work_order():
    print("\n--- Resume Work Order ---")

    wo_id = input("Enter Work Order ID: ").strip().upper()

    work_order = None

    for item in work_orders:
        if item.wo_id == wo_id:
            work_order = item
            break

    if work_order is None:
        print("Work Order not found.")
        return

    try:
        work_order.resume()
        save_current_data()

        print("\nWork Order Resumed Successfully!")
        print("Work Order ID:", work_order.wo_id)
        print("Work Order Status:", work_order.status)

    except ValueError as error:
        print("Error:", error)

def complete_work_order():
    print("\n--- Complete Work Order ---")

    wo_id = input("Enter Work Order ID: ").strip().upper()

    work_order = None

    for item in work_orders:
        if item.wo_id == wo_id:
            work_order = item
            break

    if work_order is None:
        print("Work Order not found.")
        return

    try:
        work_order.complete()
        save_current_data()

        print("\nWork Order Completed Successfully!")
        print("Work Order ID:", work_order.wo_id)
        print("Work Order Status:", work_order.status)
        print("Completed At:", work_order.completed_at)

    except ValueError as error:
        print("Error:", error)

def close_work_order():
    print("\n--- Close Work Order ---")

    wo_id = input("Enter Work Order ID: ").strip().upper()

    work_order = None

    for item in work_orders:
        if item.wo_id == wo_id:
            work_order = item
            break

    if work_order is None:
        print("Work Order not found.")
        return

    asset = None
    for item in assets:
        if item.asset_id == work_order.asset_id:
            asset = item
            break

    request = None
    for item in requests:
        if item.request_id == work_order.request_id:
            request = item
            break

    if asset is None or request is None:
        print("Asset or Request details not found.")
        return

    try:
        cause_code = input("Enter Cause Code: ").strip()
        action_taken = input("Enter Action Taken: ").strip()
        downtime_min = int(input("Enter Downtime (minutes): "))
        root_cause_text = input("Enter Root Cause (if applicable): ").strip()
        closed_by = input("Enter Technician ID: ").strip()

        repair_record = RepairRecord(
            wo_id=work_order.wo_id,
            cause_code=cause_code,
            action_taken=action_taken,
            downtime_min=downtime_min,
            root_cause_text=root_cause_text or None,
            closed_by=closed_by
        )

        work_order.close(
            repair_record,
            asset.cause_codes,
            request.priority
        )

        repair_records.append(repair_record)
        save_current_data()

        print("\nWork Order Closed Successfully!")
        print("Work Order ID:", work_order.wo_id)
        print("Work Order Status:", work_order.status)
        print("Downtime:", repair_record.downtime_min, "minutes")

    except ValueError as error:
        print("Error:", error)

def view_mttr_report():

    print("\n--- MTTR Report ---")

    try:
        asset_class = input(
            "Enter Asset Class (A/B/C) or press Enter for all: "
        ).strip().upper()

        if asset_class and asset_class not in ["A", "B", "C"]:
            raise ValueError("Asset Class must be A, B or C")

        from_date_input = input(
            "Enter From Date (YYYY-MM-DD) or press Enter to skip: "
        ).strip()

        to_date_input = input(
            "Enter To Date (YYYY-MM-DD) or press Enter to skip: "
        ).strip()

        from_date = None
        to_date = None

        if from_date_input:
            from_date = datetime.strptime(
                from_date_input, "%Y-%m-%d"
            ).date()

        if to_date_input:
            to_date = datetime.strptime(
                to_date_input, "%Y-%m-%d"
            ).date()

        report = calculate_mttr_report(
            work_orders,
            repair_records,
            assets,
            asset_class=asset_class or None,
            from_date=from_date,
            to_date=to_date
        )

        print("\nTotal Closed Work Orders:", report["count"])
        print("Average Downtime (MTTR):", report["mttr_min"], "minutes")

    except ValueError as error:
        print("Error:", str(error))

def view_repeat_failure_report():
    print("\n--- Repeat Failure Report ---")

    repeat_failures = find_repeat_failures(
        work_orders,
        repair_records,
        requests
    )

    if not repeat_failures:
        print("No repeat failures found.")
        return

    for failure in repeat_failures:
        print("\nAsset ID:", failure["asset_id"])
        print("Cause Code:", failure["cause_code"])
        print("Related Work Orders:", ", ".join(failure["wo_ids"]))

def check_work_order_sla():
    print("\n--- SLA Monitoring ---")

    wo_id = input("Enter Work Order ID: ").strip().upper()

    work_order = None

    for item in work_orders:
        if item.wo_id == wo_id:
            work_order = item
            break

    if work_order is None:
        print("Work Order not found.")
        return

    request = None

    for item in requests:
        if item.request_id == work_order.request_id:
            request = item
            break

    if request is None:
        print("Breakdown request not found.")
        return

    notification = check_sla(
        work_order,
        request,
        datetime.now()
    )

    if notification:
        print("\nSLA Breach!")
        print(notification)
    else:
        print("\nNo SLA Breach.")

def add_spare_stock():

    print("\n--- Add Spare Stock ---")

    part_no = input("Enter Part Number: ").strip().upper()

    try:
        qty = int(input("Enter Quantity: "))

        if qty < 1:
            raise ValueError("Quantity must be at least 1")

        if part_no in spare_stock:
            spare_stock[part_no] += qty
        else:
            spare_stock[part_no] = qty

        save_current_data()

        print("Spare Stock Added Successfully!")
        print("Part Number:", part_no)
        print("Added Quantity:", qty)
        print("Available Stock:", spare_stock[part_no])

    except ValueError as error:
        print("Error:", str(error))


def view_spare_stock():

    print("\n--- Available Spare Stock ---")

    if not spare_stock:
        print("No spare stock available.")
        return

    for part_no, qty in spare_stock.items():
        print("Part Number:", part_no, "| Quantity:", qty)


def display_menu():

    print("\n" + "=" * 45)
    print(" MFG-CP-06")
    print(" BREAKDOWN & CORRECTIVE WORK ORDER SYSTEM")
    print("=" * 45)

    print("1. Create Breakdown Request")
    print("2. View Breakdown Requests")
    print("3. View Work Orders")
    print("4. Register Technician")
    print("5. Assign Technician")
    print("6. Confirm Lock-out")
    print("7. Start Work Order")
    print("8. Request Parts")
    print("9. Resume Work Order")
    print("10. Complete Work Order")
    print("11. Close Work Order")
    print("12. View MTTR Report")
    print("13. View Repeat Failure Report")
    print("14. Check SLA")
    print("15. Add Spare Stock")
    print("16. View Spare Stock")
    print("0. Exit")

    print("=" * 45)


def main():

    while True:

        display_menu()

        choice = input("Enter your choice: ")

        if choice == "0":
            print("Thank you for using MFG-CP-06!")
            break

        elif choice == "1":
            create_breakdown_request()

        elif choice == "2":
            view_breakdown_requests()

        elif choice == "3":
            view_work_orders()

        elif choice == "4":
            register_technician()

        elif choice == "5":
            assign_technician()

        elif choice == "6":
            confirm_work_order_lockout()

        elif choice == "7":
            start_work_order()

        elif choice == "8":
            request_work_order_parts()

        elif choice == "9":
            resume_work_order()

        elif choice == "10":
            complete_work_order()

        elif choice == "11":
            close_work_order()

        elif choice == "12":
            view_mttr_report()

        elif choice == "13":
            view_repeat_failure_report()

        elif choice == "14":
            check_work_order_sla()

        elif choice == "15":
            add_spare_stock()

        elif choice == "16":
            view_spare_stock()

        else:
            print("This feature is not implemented yet.")


if __name__ == "__main__":
    main()
