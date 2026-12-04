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


VALID_SKILLS = ["electrical", "mechanical", "hydraulic", "instrumentation"]
VALID_ZONES = ["ZONE-1", "ZONE-2", "ZONE-3"]
VALID_SHIFTS = ["A", "B", "C"]


def ask_text(prompt, example=None):
    if example:
        prompt = f"{prompt} (e.g., {example})"
    while True:
        value = input(prompt + ": ").strip()
        if value:
            return value
        print("This field cannot be empty.")


def normalize_part_number(part_no):
    """Normalize part numbers for comparison."""
    return "".join(
        character for character in part_no.upper()
        if character.isalnum()
    )


def resolve_part_number(part_no):
    """Match user input with an existing stock part number."""
    normalized = normalize_part_number(part_no)

    for existing_part in spare_stock:
        if normalize_part_number(existing_part) == normalized:
            return existing_part

    # Standardize new part numbers.
    return part_no.strip().upper().replace(" ", "-")


def ask_choice(prompt, choices, normalize="lower"):
    allowed = [item.lower() for item in choices]
    display = " / ".join(choices)
    while True:
        value = input(f"{prompt} [{display}]: ").strip()
        if normalize == "upper":
            value = value.upper()
        else:
            value = value.lower()
        if value.lower() in allowed:
            return value.upper() if normalize == "upper" else value.lower()
        if prompt == "Enter Safety Impact":
            print("Invalid safety impact. Choose none, minor, or major.")
        elif prompt == "Enter Production Impact":
            print("Invalid production impact. Choose none, partial, or line_down.")
        else:
            print(f"Invalid value. Choose: {display}.")


def ask_yes_no(prompt):
    while True:
        value = input(f"{prompt} [yes / no]: ").strip().lower()
        if value in ["yes", "y"]:
            return True
        if value in ["no", "n"]:
            return False
        print("Please enter yes or no.")


def ask_work_order():
    if not work_orders:
        print("No work orders available. Create a breakdown request first.")
        return None
    print("Available Work Order IDs:", ", ".join(item.wo_id for item in work_orders))
    wo_id = ask_text("Enter Work Order ID", "WO001").upper()
    for item in work_orders:
        if item.wo_id.upper() == wo_id:
            return item
    print("Work Order not found.")
    return None


def ask_positive_integer(prompt):
    while True:
        value = input(prompt + ": ").strip()
        try:
            number = int(value)
            if number > 0:
                return number
        except ValueError:
            pass
        print("Please enter a whole number greater than 0.")


def ask_non_negative_number(prompt):
    while True:
        value = input(prompt + ": ").strip()
        try:
            number = float(value)
            if number >= 0:
                return number
        except ValueError:
            pass
        print("Please enter a number greater than or equal to 0.")


def ask_non_negative_integer(prompt):
    while True:
        value = input(prompt + ": ").strip()
        try:
            number = int(value)
            if number >= 0:
                return number
        except ValueError:
            pass
        print("Please enter a whole number greater than or equal to 0.")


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

    asset_id = ask_text("Enter Asset ID", "MOTOR-001")
    zone = ask_choice("Enter Asset Zone", VALID_ZONES, normalize="upper")
    criticality = ask_choice("Enter Asset Criticality", ["A", "B", "C"], normalize="upper")

    while True:
        raw_energy_types = input(
            "Enter Energy Types (comma separated: electrical, mechanical, hydraulic, instrumentation): "
        ).strip().lower()
        energy_types = [item.strip() for item in raw_energy_types.split(",") if item.strip()]
        if energy_types and all(item in VALID_SKILLS for item in energy_types):
            energy_types = list(dict.fromkeys(energy_types))
            break
        print("Enter one or more valid energy types from the list shown.")

    while True:
        raw_codes = input(
            "Enter Cause Codes (comma separated, e.g., MOTOR_FAILURE, BEARING_WEAR): "
        ).strip()
        cause_codes = [item.strip().upper() for item in raw_codes.split(",") if item.strip()]
        if cause_codes:
            break
        print("Enter at least one cause code. You can enter a new code if needed.")

    skill_required = ask_choice("Enter Required Skill", VALID_SKILLS)
    reported_by = ask_text("Enter Reporter Name", "Operator-01")
    symptom = ask_text("Enter Symptoms", "Motor is overheating and making unusual noise")
    safety_impact = ask_choice("Enter Safety Impact", ["none", "minor", "major"])
    production_impact = ask_choice("Enter Production Impact", ["none", "partial", "line_down"])

    try:
        asset = Assets(
            asset_id=asset_id,
            zone=zone,
            criticality=criticality,
            energy_types=energy_types,
            cause_codes=cause_codes
        )
        priority = calculate_priority(safety_impact, production_impact, asset.criticality)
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

        assets.append(asset)
        requests.append(request)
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

    tech_id = ask_text("Enter Technician ID", "TECH-001").upper()

    while any(item.tech_id.upper() == tech_id for item in technicians):
        print("This Technician ID already exists. Enter a different ID.")
        tech_id = ask_text("Enter Technician ID", "TECH-002").upper()

    while True:
        raw_skills = input(
            "Enter Technician Skills (comma separated: electrical, mechanical, hydraulic, instrumentation): "
        ).strip().lower()
        skills = [item.strip() for item in raw_skills.split(",") if item.strip()]
        if skills and all(item in VALID_SKILLS for item in skills):
            skills = list(dict.fromkeys(skills))
            break
        print("Enter one or more valid skills from the list shown.")

    zone = ask_choice("Enter Technician Zone", VALID_ZONES, normalize="upper")
    shift = ask_choice("Enter Technician Shift", VALID_SHIFTS, normalize="upper")
    on_call = ask_yes_no("Is the Technician On-call?")
    absent = ask_yes_no("Is the Technician Absent?")

    technician = Technician(
        tech_id=tech_id,
        skills=skills,
        zone=zone,
        shift=shift,
        on_call=on_call,
        absent=absent
    )
    technicians.append(technician)
    save_current_data()

    print("\nTechnician Registered Successfully!")
    print("Technician ID:", technician.tech_id)
    print("Skills:", ", ".join(technician.skills))
    print("Zone:", technician.zone)
    print("Shift:", technician.shift)
    print("On-call:", technician.on_call)
    print("Absent:", technician.absent)

def assign_technician():
    print("\n--- Assign Technician ---")
    work_order = ask_work_order()
    if work_order is None:
        return

    current_shift = ask_choice("Enter Current Shift", VALID_SHIFTS, normalize="upper")

    request = next(
        (item for item in requests if item.request_id.upper() == work_order.request_id.upper()),
        None
    )
    asset = next(
        (item for item in assets if item.asset_id.upper() == work_order.asset_id.upper()),
        None
    )

    if request is None or asset is None:
        print("Request or Asset details not found.")
        return

    open_work_orders = {}
    for technician in technicians:
        open_work_orders[technician.tech_id] = sum(
            1 for item in work_orders
            if item.technician_id == technician.tech_id and item.status != "closed"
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
    print("\n--- Confirm Lock-out / Tag-out ---")
    work_order = ask_work_order()
    if work_order is None:
        return

    lock_number = ask_text("Enter Lock Number", "LOCK-001").upper()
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
    work_order = ask_work_order()
    if work_order is None:
        return

    asset = next(
        (item for item in assets if item.asset_id.upper() == work_order.asset_id.upper()),
        None
    )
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
    print("\n--- Request Spare Parts ---")
    work_order = ask_work_order()
    if work_order is None:
        return

    if work_order.status not in ["in_progress", "waiting_parts"]:
        print("Parts can only be requested for in-progress or waiting-parts work orders.")
        return

    print("Available Part Numbers:", ", ".join(sorted(spare_stock)) if spare_stock else "No stock")
    example_part = next(iter(spare_stock), "PART-001")
    part_no = ask_text("Enter Part Number", example_part)
    part_no = resolve_part_number(part_no)
    qty = ask_positive_integer("Enter Quantity")
    unit_cost = ask_non_negative_number("Enter Unit Cost")

    try:
        part_issue = issue_part(
            spare_stock, part_issues, work_order.wo_id, part_no, qty, unit_cost
        )
        if work_order.status == "in_progress":
            work_order.request_parts()
        save_current_data()

        part_cost = qty * unit_cost
        total_cost = work_order_parts_cost(part_issues, work_order.wo_id)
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
    work_order = ask_work_order()
    if work_order is None:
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
    work_order = ask_work_order()
    if work_order is None:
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
    work_order = ask_work_order()
    if work_order is None:
        return

    asset = next(
        (item for item in assets if item.asset_id.upper() == work_order.asset_id.upper()),
        None
    )
    request = next(
        (item for item in requests if item.request_id.upper() == work_order.request_id.upper()),
        None
    )
    if asset is None or request is None:
        print("Asset or Request details not found.")
        return

    cause_code = ask_text("Enter Confirmed Cause Code", "MOTOR_FAILURE").upper()
    action_taken = ask_text("Enter Repair Action Taken", "Replaced the damaged motor bearing")
    downtime_min = ask_non_negative_integer("Enter Downtime in Minutes")
    root_cause_text = input(
        "Enter Root Cause (required for P1/P2, if applicable): "
    ).strip()
    closed_by = ask_text("Enter Closing Technician ID", "TECH-001").upper()

    try:
        repair_record = RepairRecord(
            wo_id=work_order.wo_id,
            cause_code=cause_code,
            action_taken=action_taken,
            downtime_min=downtime_min,
            root_cause_text=root_cause_text or None,
            closed_by=closed_by
        )
        work_order.close(repair_record, asset.cause_codes, request.priority)
        repair_records.append(repair_record)
        save_current_data()
        print("\nWork Order Closed Successfully!")
        print("Work Order ID:", work_order.wo_id)
        print("Work Order Status:", work_order.status)
        print("Confirmed Cause Code:", repair_record.cause_code)
        print("Downtime:", repair_record.downtime_min, "minutes")
    except ValueError as error:
        print("Error:", error)

def view_mttr_report():
    print("\n--- MTTR Report ---")

    asset_class = input(
        "Enter Asset Class [A / B / C] (press Enter for all): "
    ).strip().upper()
    while asset_class and asset_class not in ["A", "B", "C"]:
        print("Invalid Asset Class. Choose A, B, C, or press Enter for all.")
        asset_class = input("Enter Asset Class [A / B / C]: ").strip().upper()

    def read_date(prompt):
        while True:
            value = input(prompt + " (YYYY-MM-DD, press Enter to skip): ").strip()
            if not value:
                return None
            try:
                return datetime.strptime(value, "%Y-%m-%d").date()
            except ValueError:
                print("Invalid date. Please use YYYY-MM-DD.")

    from_date = read_date("Enter From Date")
    to_date = read_date("Enter To Date")

    try:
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
    work_order = ask_work_order()
    if work_order is None:
        return

    request = next(
        (item for item in requests if item.request_id.upper() == work_order.request_id.upper()),
        None
    )
    if request is None:
        print("Breakdown request not found.")
        return

    notification = check_sla(work_order, request, datetime.now())
    if notification:
        print("\nSLA Breach!")
        print(notification)
    else:
        print("\nNo SLA Breach.")

def add_spare_stock():
    print("\n--- Add Spare Stock ---")
    part_no = ask_text("Enter Part Number", "PART-013")
    part_no = resolve_part_number(part_no)
    qty = ask_positive_integer("Enter Quantity to Add")

    if part_no in spare_stock:
        spare_stock[part_no] += qty
    else:
        spare_stock[part_no] = qty

    save_current_data()
    print("Spare Stock Added Successfully!")
    print("Part Number:", part_no)
    print("Added Quantity:", qty)
    print("Available Stock:", spare_stock[part_no])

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

        choice = input("Enter your choice [0-16]: ").strip()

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
