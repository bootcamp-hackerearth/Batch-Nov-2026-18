from datetime import datetime, time, timedelta, timezone

import storage
from exceptions import (
    LockoutRequiredError,
    MaintenanceError,
    NoTechnicianError,
    PartStockError,
    RepairRecordError,
)
from models import (
    VALID_CRITICALITIES,
    VALID_ENERGY_TYPES,
    VALID_SHIFTS,
    Asset,
    PartIssue,
    RepairRecord,
    Technician,
    WorkOrder,
)
from services import IntakeService, ReportService, SlaService, WorkOrderService

VALID_SAFETY_IMPACTS = ("none", "minor", "major")
VALID_PRODUCTION_IMPACTS = ("none", "partial", "line_down")
VALID_SKILLS = ("electrical", "mechanical", "hydraulic")

EXAMPLE_ASSET_ID = "A-100"
EXAMPLE_TECH_ID = "T-100"
EXAMPLE_PART_NO = "PART-100"


def section(title):
    print()
    print(title)
    print("-" * len(title))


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
    print("17. Run Full Lifecycle Demo")
    print("0. Exit")
    print("=" * 45)


class MaintenanceCLI:
    def __init__(self):
        self.assets = []
        self.requests = []
        self.work_orders = []
        self.technicians = []
        self.part_issues = []
        self.repair_records = []
        self.spare_stock = {}

        self.intake = IntakeService()
        self.work_orders_service = WorkOrderService()
        self.reports = ReportService()
        self.sla = SlaService()

    def run(self):
        actions = {
            "1": self.create_breakdown_request,
            "2": self.view_breakdown_requests,
            "3": self.view_work_orders,
            "4": self.register_technician,
            "5": self.assign_technician,
            "6": self.confirm_work_order_lockout,
            "7": self.start_work_order,
            "8": self.request_work_order_parts,
            "9": self.resume_work_order,
            "10": self.complete_work_order,
            "11": self.close_work_order,
            "12": self.view_mttr_report,
            "13": self.view_repeat_failure_report,
            "14": self.check_work_order_sla,
            "15": self.add_spare_stock,
            "16": self.view_spare_stock,
            "17": self.run_lifecycle_demo,
        }

        while True:
            display_menu()
            choice = input("Enter your choice [0-17]: ").strip()

            if choice == "0":
                print("Thank you for using MFG-CP-06!")
                return 0

            action = actions.get(choice)
            if action is None:
                print("Invalid choice. Enter a number from 0 to 17.")
                continue

            try:
                action()
            except (KeyboardInterrupt, EOFError):
                print("\nInput cancelled.")
                return 0

    def ask_text(self, prompt, example=None):
        if example:
            prompt = f"{prompt} (e.g., {example})"
        while True:
            value = input(prompt + ": ").strip()
            if value:
                return value
            print("This field cannot be empty.")

    def ask_choice(self, prompt, choices, normalize="lower"):
        display = " / ".join(choices)
        allowed = [choice.lower() for choice in choices]
        while True:
            value = input(f"{prompt} [{display}]: ").strip()
            if normalize == "upper":
                value = value.upper()
            else:
                value = value.lower()
            if value.lower() in allowed:
                return value.upper() if normalize == "upper" else value.lower()
            print(f"Invalid value. Choose: {display}.")

    def ask_yes_no(self, prompt):
        while True:
            value = input(f"{prompt} [yes / no]: ").strip().lower()
            if value in {"yes", "y"}:
                return True
            if value in {"no", "n"}:
                return False
            print("Please enter yes or no.")

    def ask_int(self, prompt, minimum=0):
        while True:
            value = input(prompt + ": ").strip()
            try:
                number = int(value)
            except ValueError:
                number = None
            if number is not None and number >= minimum:
                return number
            print(f"Please enter a whole number of at least {minimum}.")

    def ask_float(self, prompt, minimum=0.0):
        while True:
            value = input(prompt + ": ").strip()
            try:
                number = float(value)
            except ValueError:
                number = None
            if number is not None and number >= minimum:
                return number
            print(f"Please enter a number of at least {minimum}.")

    def ask_energy_types(self):
        while True:
            raw = input(
                "Enter Energy Types (comma separated: "
                "electrical, mechanical, hydraulic): "
            ).strip().lower()
            values = [item.strip() for item in raw.split(",") if item.strip()]
            if all(item in VALID_ENERGY_TYPES for item in values):
                return list(dict.fromkeys(values))
            print("Enter valid energy types from the list shown.")

    def ask_cause_codes(self):
        while True:
            raw = input(
                "Enter Cause Codes (comma separated, e.g., "
                "CAUSE-100, CAUSE-101): "
            ).strip()
            values = [
                item.strip().upper() for item in raw.split(",") if item.strip()
            ]
            if values:
                return list(dict.fromkeys(values))
            print("Enter at least one cause code.")

    def ask_skills(self):
        while True:
            raw = input(
                "Enter Technician Skills (comma separated: "
                "electrical, mechanical, hydraulic): "
            ).strip().lower()
            values = [item.strip() for item in raw.split(",") if item.strip()]
            if values and all(item in VALID_SKILLS for item in values):
                return list(dict.fromkeys(values))
            print("Enter one or more valid skills from the list shown.")

    def ask_work_order(self):
        if not self.work_orders:
            print("No work orders available. Create a breakdown request first.")
            return None

        print(
            "Available Work Order IDs:",
            ", ".join(item.wo_id for item in self.work_orders),
        )
        wo_id = self.ask_text(
            "Enter Work Order ID",
            self.work_orders[0].wo_id,
        ).upper()
        for work_order in self.work_orders:
            if work_order.wo_id.upper() == wo_id:
                return work_order
        print("Work Order not found.")
        return None

    def find_asset(self, asset_id):
        return next(
            (
                item
                for item in self.assets
                if item.asset_id.upper() == asset_id.upper()
            ),
            None,
        )

    def find_request(self, request_id):
        return next(
            (
                item
                for item in self.requests
                if item.request_id.upper() == request_id.upper()
            ),
            None,
        )

    @staticmethod
    def next_id(prefix, existing_ids, width=3):
        number = 1
        while f"{prefix}{number:0{width}d}" in existing_ids:
            number += 1
        return f"{prefix}{number:0{width}d}"

    @staticmethod
    def normalize_part_number(part_no):
        return "".join(
            character for character in part_no.upper() if character.isalnum()
        )

    def resolve_part_number(self, part_no):
        normalized = self.normalize_part_number(part_no)
        for existing in self.spare_stock:
            if self.normalize_part_number(existing) == normalized:
                return existing
        return part_no.strip().upper().replace(" ", "-")

    def create_breakdown_request(self):
        print("\n--- Create Breakdown Request ---")

        asset_id = self.ask_text(
            "Enter Asset ID",
            EXAMPLE_ASSET_ID,
        ).upper()
        asset = self.find_asset(asset_id)
        new_asset = None

        if asset is None:
            zone = self.ask_text("Enter Asset Zone", "Zone 1")
            criticality = self.ask_choice(
                "Enter Asset Criticality",
                sorted(VALID_CRITICALITIES),
                normalize="upper",
            )
            energy_types = self.ask_energy_types()
            cause_codes = self.ask_cause_codes()
            try:
                new_asset = Asset(
                    asset_id=asset_id,
                    zone=zone,
                    criticality=criticality,
                    energy_types=energy_types,
                    cause_codes=cause_codes,
                )
            except MaintenanceError as error:
                print(f"Error: {error}")
                return
            asset = new_asset
        else:
            print(f"Using existing asset {asset.asset_id} in {asset.zone}.")

        skill_required = self.ask_choice(
            "Enter Required Skill",
            list(VALID_SKILLS),
        )
        reported_by = self.ask_text("Enter Reporter Name", "Operator 100")
        symptom = self.ask_text(
            "Enter Symptoms",
            "Motor trips on start",
        )
        safety_impact = self.ask_choice(
            "Enter Safety Impact",
            list(VALID_SAFETY_IMPACTS),
        )
        production_impact = self.ask_choice(
            "Enter Production Impact",
            list(VALID_PRODUCTION_IMPACTS),
        )

        request_id = self.next_id(
            "REQ-",
            {item.request_id for item in self.requests},
        )
        wo_id = self.next_id(
            "WO-",
            {item.wo_id for item in self.work_orders},
        )
        created_at = datetime.now(timezone.utc)

        try:
            request = self.intake.create_request(
                asset_id=asset.asset_id,
                reported_by=reported_by,
                symptom=symptom,
                safety_impact=safety_impact,
                production_impact=production_impact,
                criticality=asset.criticality,
                request_id=request_id,
                created_at=created_at,
            )
            due_by = self.intake.calculate_due_by(
                request.priority,
                created_at,
            )
        except ValueError as error:
            print(f"Error: {error}")
            return

        work_order = WorkOrder(
            wo_id=wo_id,
            request_id=request.request_id,
            asset_id=asset.asset_id,
            status="new",
            skill_required=skill_required,
            technician_id=None,
            lock_out_confirmed=False,
            lock_number=None,
            due_by=due_by,
        )

        if new_asset is not None:
            self.assets.append(new_asset)
        self.requests.append(request)
        self.work_orders.append(work_order)

        print("\nBreakdown Request Created Successfully!")
        print("Request ID:", request.request_id)
        print("Work Order ID:", work_order.wo_id)
        print("Work Order Status:", work_order.status)
        print("Asset ID:", request.asset_id)
        print("Priority:", request.priority)
        print("Created At:", request.created_at)
        print("Response Deadline:", due_by)

    def view_breakdown_requests(self):
        print("\n--- Breakdown Requests ---")

        if not self.requests:
            print("No breakdown requests found.")
            return

        for request in self.requests:
            print("\nRequest ID:", request.request_id)
            print("Asset ID:", request.asset_id)
            print("Reported By:", request.reported_by)
            print("Symptom:", request.symptom)
            print("Safety Impact:", request.safety_impact)
            print("Production Impact:", request.production_impact)
            print("Priority:", request.priority)
            print("Created At:", request.created_at)

    def view_work_orders(self):
        print("\n--- Work Orders ---")

        if not self.work_orders:
            print("No work orders found.")
            return

        for work_order in self.work_orders:
            print("\nWork Order ID:", work_order.wo_id)
            print("Request ID:", work_order.request_id)
            print("Asset ID:", work_order.asset_id)
            print("Status:", work_order.status)
            print("Required Skill:", work_order.skill_required)
            print("Technician ID:", work_order.technician_id)
            print("Lock-out Confirmed:", work_order.lock_out_confirmed)
            print("Lock Number:", work_order.lock_number)
            print("Due By:", work_order.due_by)
            print("Started At:", work_order.started_at)
            print("Completed At:", work_order.completed_at)
            print("Closed At:", work_order.closed_at)
            print("Parts Cost:", work_order.parts_cost)

    def register_technician(self):
        print("\n--- Register Technician ---")

        tech_id = self.ask_text(
            "Enter Technician ID",
            EXAMPLE_TECH_ID,
        ).upper()
        while any(
            item.tech_id.upper() == tech_id for item in self.technicians
        ):
            print("This Technician ID already exists. Enter a different ID.")
            tech_id = self.ask_text(
                "Enter Technician ID",
                "T-101",
            ).upper()

        skills = self.ask_skills()
        zone = self.ask_text("Enter Technician Zone", "Zone 1")
        shift = self.ask_choice(
            "Enter Technician Shift",
            sorted(VALID_SHIFTS),
            normalize="upper",
        )
        on_call = self.ask_yes_no("Is the Technician On-call?")
        absent = self.ask_yes_no("Is the Technician Absent?")

        try:
            technician = Technician(
                tech_id=tech_id,
                skills=skills,
                zone=zone,
                shift=shift,
                on_call=on_call,
                absent=absent,
            )
        except MaintenanceError as error:
            print(f"Error: {error}")
            return

        self.technicians.append(technician)

        print("\nTechnician Registered Successfully!")
        print("Technician ID:", technician.tech_id)
        print("Skills:", ", ".join(technician.skills))
        print("Zone:", technician.zone)
        print("Shift:", technician.shift)
        print("On-call:", technician.on_call)
        print("Absent:", technician.absent)

    def assign_technician(self):
        print("\n--- Assign Technician ---")
        work_order = self.ask_work_order()
        if work_order is None:
            return

        current_shift = self.ask_choice(
            "Enter Current Shift",
            sorted(VALID_SHIFTS),
            normalize="upper",
        )

        request = self.find_request(work_order.request_id)
        asset = self.find_asset(work_order.asset_id)
        if request is None or asset is None:
            print("Request or Asset details not found.")
            return

        try:
            technician = self.work_orders_service.dispatch(
                self.technicians,
                self.work_orders,
                asset,
                work_order.skill_required,
                current_shift,
                request.priority,
            )
        except NoTechnicianError as error:
            print(f"No suitable technician available: {error}")
            print(
                "Notify maintenance supervisor: "
                f"No technician available for Work Order {work_order.wo_id}"
            )
            return

        try:
            self.work_orders_service.assign(work_order, technician.tech_id)
        except MaintenanceError as error:
            print(f"Error: {error}")
            return

        print("\nTechnician Assigned Successfully!")
        print("Work Order ID:", work_order.wo_id)
        print("Technician ID:", technician.tech_id)
        print("Work Order Status:", work_order.status)

    def confirm_work_order_lockout(self):
        print("\n--- Confirm Lock-out / Tag-out ---")
        work_order = self.ask_work_order()
        if work_order is None:
            return

        lock_number = self.ask_text("Enter Lock Number", "LOCK-001").upper()
        try:
            self.work_orders_service.confirm_lockout(
                work_order,
                lock_number,
            )
        except MaintenanceError as error:
            print(f"Error: {error}")
            return

        print("\nLock-out Confirmed Successfully!")
        print("Work Order ID:", work_order.wo_id)
        print("Lock Number:", work_order.lock_number)
        print("Lock-out Confirmed:", work_order.lock_out_confirmed)

    def start_work_order(self):
        print("\n--- Start Work Order ---")
        work_order = self.ask_work_order()
        if work_order is None:
            return

        asset = self.find_asset(work_order.asset_id)
        if asset is None:
            print("Asset not found.")
            return

        try:
            self.work_orders_service.start(work_order, asset)
        except MaintenanceError as error:
            print(f"Error: {error}")
            return

        print("\nWork Order Started Successfully!")
        print("Work Order ID:", work_order.wo_id)
        print("Work Order Status:", work_order.status)
        print("Started At:", work_order.started_at)

    def request_work_order_parts(self):
        print("\n--- Request Spare Parts ---")
        work_order = self.ask_work_order()
        if work_order is None:
            return

        if work_order.status not in {"in_progress", "waiting_parts"}:
            print(
                "Parts can only be requested for in-progress or "
                "waiting-parts work orders."
            )
            return

        print(
            "Available Part Numbers:",
            ", ".join(sorted(self.spare_stock)) if self.spare_stock else "No stock",
        )
        example_part = next(iter(self.spare_stock), EXAMPLE_PART_NO)
        part_no = self.ask_text("Enter Part Number", example_part)
        part_no = self.resolve_part_number(part_no)
        qty = self.ask_int("Enter Quantity", minimum=1)
        unit_cost = self.ask_float("Enter Unit Cost", minimum=0.0)

        part_issue = PartIssue(
            id=max(
                (item.id for item in self.part_issues),
                default=0,
            )
            + 1,
            wo_id=work_order.wo_id,
            part_no=part_no,
            qty=qty,
            unit_cost=unit_cost,
        )

        try:
            self.work_orders_service.consume_parts(
                self.spare_stock,
                [part_issue],
            )
            if work_order.status == "in_progress":
                self.work_orders_service.request_parts(work_order)
        except MaintenanceError as error:
            print(f"Error: {error}")
            return

        self.part_issues.append(part_issue)
        work_order.parts_cost += part_issue.total_cost()

        total_cost = sum(
            item.total_cost()
            for item in self.part_issues
            if item.wo_id == work_order.wo_id
        )
        print("\nParts Requested Successfully!")
        print("Part Issue ID:", part_issue.id)
        print("Work Order ID:", part_issue.wo_id)
        print("Part Number:", part_issue.part_no)
        print("Quantity:", part_issue.qty)
        print("Unit Cost:", part_issue.unit_cost)
        print("Part Cost:", part_issue.total_cost())
        print("Total Parts Cost:", total_cost)
        print("Remaining Stock:", self.spare_stock[part_no])
        print("Work Order Status:", work_order.status)

    def resume_work_order(self):
        print("\n--- Resume Work Order ---")
        work_order = self.ask_work_order()
        if work_order is None:
            return

        try:
            self.work_orders_service.resume(work_order)
        except MaintenanceError as error:
            print(f"Error: {error}")
            return

        print("\nWork Order Resumed Successfully!")
        print("Work Order ID:", work_order.wo_id)
        print("Work Order Status:", work_order.status)

    def complete_work_order(self):
        print("\n--- Complete Work Order ---")
        work_order = self.ask_work_order()
        if work_order is None:
            return

        try:
            self.work_orders_service.complete(work_order)
        except MaintenanceError as error:
            print(f"Error: {error}")
            return

        print("\nWork Order Completed Successfully!")
        print("Work Order ID:", work_order.wo_id)
        print("Work Order Status:", work_order.status)
        print("Completed At:", work_order.completed_at)

    def close_work_order(self):
        print("\n--- Close Work Order ---")
        work_order = self.ask_work_order()
        if work_order is None:
            return

        if work_order.status != "completed":
            print(
                "Error: cannot close work order from status "
                f"{work_order.status}"
            )
            return

        asset = self.find_asset(work_order.asset_id)
        request = self.find_request(work_order.request_id)
        if asset is None or request is None:
            print("Asset or Request details not found.")
            return

        cause_code = self.ask_text(
            "Enter Confirmed Cause Code",
            asset.cause_codes[0],
        ).upper()
        action_taken = self.ask_text(
            "Enter Repair Action Taken",
            "Replaced the bearing",
        )
        downtime_min = self.ask_int(
            "Enter Downtime in Minutes",
            minimum=0,
        )
        root_cause_text = input(
            "Enter Root Cause (required for P1/P2, if applicable): "
        ).strip()
        closed_by = self.ask_text(
            "Enter Closing Technician ID",
            work_order.technician_id or EXAMPLE_TECH_ID,
        ).upper()

        try:
            repair_record = self.work_orders_service.close_work_order(
                work_order=work_order,
                asset=asset,
                priority=request.priority,
                cause_code=cause_code,
                action_taken=action_taken,
                downtime_min=downtime_min,
                root_cause_text=root_cause_text or None,
                closed_by=closed_by,
                parts_used=[],
                stock=self.spare_stock,
            )
        except MaintenanceError as error:
            print(f"Error: {error}")
            return

        self.repair_records.append(repair_record)
        print("\nWork Order Closed Successfully!")
        print("Work Order ID:", work_order.wo_id)
        print("Work Order Status:", work_order.status)
        print("Confirmed Cause Code:", repair_record.cause_code)
        print("Downtime:", repair_record.downtime_min, "minutes")

    def view_mttr_report(self):
        print("\n--- MTTR Report ---")

        asset_class = input(
            "Enter Asset Class [A / B / C] (press Enter for all): "
        ).strip().upper()
        while asset_class and asset_class not in VALID_CRITICALITIES:
            print("Invalid Asset Class. Choose A, B, C, or press Enter for all.")
            asset_class = input("Enter Asset Class [A / B / C]: ").strip().upper()

        def read_date(prompt):
            while True:
                value = input(
                    prompt + " (YYYY-MM-DD, press Enter to skip): "
                ).strip()
                if not value:
                    return None
                try:
                    return datetime.strptime(value, "%Y-%m-%d").replace(
                        tzinfo=timezone.utc
                    )
                except ValueError:
                    print("Invalid date. Please use YYYY-MM-DD.")

        from_date = read_date("Enter From Date")
        to_date = read_date("Enter To Date")

        if from_date is None:
            from_date = datetime.min.replace(tzinfo=timezone.utc)
        else:
            from_date = datetime.combine(
                from_date.date(),
                time.min,
                tzinfo=timezone.utc,
            )
        if to_date is None:
            to_date = datetime.max.replace(tzinfo=timezone.utc)
        else:
            to_date = datetime.combine(
                to_date.date(),
                time.max,
                tzinfo=timezone.utc,
            )

        assets = [
            asset
            for asset in self.assets
            if not asset_class or asset.criticality == asset_class
        ]
        asset_ids = {asset.asset_id for asset in assets}
        closed_work_orders = [
            work_order
            for work_order in self.work_orders
            if work_order.is_closed()
            and work_order.asset_id in asset_ids
            and work_order.closed_at is not None
            and from_date <= work_order.closed_at <= to_date
        ]

        mttr = self.reports.mttr(
            self.work_orders,
            self.repair_records,
            assets,
            from_date,
            to_date,
        )
        print("\nTotal Closed Work Orders:", len(closed_work_orders))
        print("Average Downtime (MTTR):", f"{mttr:.1f} minutes")

    def view_repeat_failure_report(self):
        print("\n--- Repeat Failure Report ---")

        repeats = self.reports.repeat_failures(
            self.work_orders,
            self.repair_records,
        )
        if not repeats:
            print("No repeat failures found.")
            return

        work_orders_by_id = {
            work_order.wo_id: work_order for work_order in self.work_orders
        }
        for repair_record in repeats:
            work_order = work_orders_by_id.get(repair_record.wo_id)
            asset_id = (
                work_order.asset_id if work_order is not None else "unknown"
            )
            print("\nAsset ID:", asset_id)
            print("Cause Code:", repair_record.cause_code)
            print("Related Work Order:", repair_record.wo_id)

    def check_work_order_sla(self):
        print("\n--- SLA Monitoring ---")
        work_order = self.ask_work_order()
        if work_order is None:
            return

        request = self.find_request(work_order.request_id)
        if request is None:
            print("Breakdown request not found.")
            return

        notifications = self.sla.monitor([work_order], [request])
        if not notifications:
            print("\nNo SLA Breach.")
            return

        for notification in notifications:
            print("\nSLA Breach!")
            print(
                f"Level {notification['level']} "
                f"{notification['priority']}: "
                f"{notification['message']}"
            )

    def add_spare_stock(self):
        print("\n--- Add Spare Stock ---")
        part_no = self.ask_text("Enter Part Number", EXAMPLE_PART_NO)
        part_no = self.resolve_part_number(part_no)
        qty = self.ask_int("Enter Quantity to Add", minimum=1)

        self.spare_stock[part_no] = self.spare_stock.get(part_no, 0) + qty
        print("Spare Stock Added Successfully!")
        print("Part Number:", part_no)
        print("Added Quantity:", qty)
        print("Available Stock:", self.spare_stock[part_no])

    def view_spare_stock(self):
        print("\n--- Available Spare Stock ---")

        if not self.spare_stock:
            print("No spare stock available.")
            return

        for part_no, qty in self.spare_stock.items():
            print("Part Number:", part_no, "| Quantity:", qty)

    @staticmethod
    def demo_skill(asset, technicians):
        for technician in technicians:
            if technician.zone != asset.zone:
                continue
            for skill in asset.energy_types:
                if skill in technician.skills:
                    return skill
        if asset.energy_types:
            return asset.energy_types[0]
        return "electrical"

    @staticmethod
    def demo_shift(technicians, asset, skill):
        for technician in technicians:
            if technician.can_handle(skill, technician.shift, asset.zone):
                return technician.shift
        return "A"

    def run_lifecycle_demo(self):
        (
            assets,
            requests,
            _work_orders,
            technicians,
            _part_issues,
            _repair_records,
        ) = storage.load_data()
        spare_stock = storage.load_spare_stock()

        if not assets or not technicians:
            print("Sample data is incomplete. Run `python scripts/seed.py` first.")
            return

        section("Seeded data")
        print(f"Assets: {len(assets)}")
        print(f"Technicians: {len(technicians)}")
        print(f"Parts in stock: {len(spare_stock)}")

        asset = next(
            (item for item in assets if item.asset_id == "A-001"),
            assets[0],
        )
        request = next(
            (
                item
                for item in requests
                if item.asset_id == asset.asset_id
            ),
            requests[0] if requests else None,
        )
        if request is None:
            print("No sample breakdown request found.")
            return

        skill_required = self.demo_skill(asset, technicians)
        current_shift = self.demo_shift(technicians, asset, skill_required)
        technician_preview = next(
            (
                item
                for item in technicians
                if item.can_handle(skill_required, current_shift, asset.zone)
            ),
            technicians[0],
        )

        print(
            f"Demo asset: {asset.asset_id} "
            f"({asset.zone}, criticality {asset.criticality})"
        )
        print(
            f"Seed technician: {technician_preview.tech_id} "
            f"({technician_preview.zone}, shift {technician_preview.shift})"
        )

        section("T-01 - Intake and priority (F-01/F-02)")
        due_by = self.intake.calculate_due_by(
            request.priority,
            request.created_at,
        )
        print(f"Request {request.request_id}: priority {request.priority}")
        print(f"Due by {due_by.isoformat()}")

        work_order = WorkOrder(
            wo_id="WO-DEMO-001",
            request_id=request.request_id,
            asset_id=asset.asset_id,
            status="new",
            skill_required=skill_required,
            technician_id=None,
            lock_out_confirmed=False,
            lock_number=None,
            due_by=due_by,
        )

        section("T-02 - Technician dispatch (F-04)")
        try:
            dispatched = self.work_orders_service.dispatch(
                technicians,
                [work_order],
                asset,
                skill_required,
                current_shift,
                request.priority,
            )
        except NoTechnicianError as error:
            print(f"Dispatch failed: {error}")
            return

        print(f"Selected technician: {dispatched.tech_id}")
        self.work_orders_service.assign(work_order, dispatched.tech_id)
        print(f"Assigned: status {work_order.status}")

        section("T-03 - Lock-out safety (F-05)")
        try:
            self.work_orders_service.start(work_order, asset)
        except LockoutRequiredError as error:
            print(f"Blocked before lock-out: {error}")

        self.work_orders_service.confirm_lockout(
            work_order,
            "LOCK-DEMO-001",
        )
        print(f"Lock-out confirmed: {work_order.lock_number}")
        self.work_orders_service.start(work_order, asset)
        started_at_text = (
            work_order.started_at.isoformat()
            if work_order.started_at is not None
            else "unknown"
        )
        print(
            f"Work started: status {work_order.status}, "
            f"started at {started_at_text}"
        )

        section("T-08 - Parts consumption (F-06)")
        part_no = next(
            (part for part, qty in spare_stock.items() if qty >= 2),
            None,
        )
        parts_used = []
        if part_no is None:
            print("No spare part with at least 2 units; skipping parts demo.")
        else:
            excess_part = PartIssue(
                id=99,
                wo_id=work_order.wo_id,
                part_no=part_no,
                qty=999,
                unit_cost=25.0,
            )
            try:
                self.work_orders_service.consume_parts(
                    spare_stock,
                    [excess_part],
                )
            except PartStockError as error:
                print(f"Blocked by stock check: {error}")

            parts_used = [
                PartIssue(
                    id=1,
                    wo_id=work_order.wo_id,
                    part_no=part_no,
                    qty=2,
                    unit_cost=25.0,
                )
            ]
            print(f"Stock before: {part_no} = {spare_stock[part_no]}")
            self.work_orders_service.request_parts(work_order)
            print(f"Waiting for parts: status {work_order.status}")
            self.work_orders_service.resume(work_order)
            print(f"Parts received: status {work_order.status}")
            print(
                f"Parts used: {parts_used[0].qty} x {part_no} "
                f"at {parts_used[0].unit_cost:.2f}"
            )

        section("T-04 - Repair closure (F-06/F-03)")
        self.work_orders_service.complete(work_order)
        print(f"Work completed: status {work_order.status}")

        try:
            self.work_orders_service.close(work_order, None, asset)
        except RepairRecordError as error:
            print(f"Blocked without repair record: {error}")

        repair_record = self.work_orders_service.close_work_order(
            work_order=work_order,
            asset=asset,
            priority=request.priority,
            cause_code=asset.cause_codes[0],
            action_taken="Replaced faulty pump seal",
            downtime_min=45,
            root_cause_text="Seal failed due to wear",
            closed_by=dispatched.tech_id,
            parts_used=parts_used,
            stock=spare_stock,
        )
        print(
            f"Repair record {repair_record.wo_id}: "
            f"cause {repair_record.cause_code}, "
            f"downtime {repair_record.downtime_min} min"
        )
        closed_at_text = (
            work_order.closed_at.isoformat()
            if work_order.closed_at is not None
            else "unknown"
        )
        print(
            f"Closed: status {work_order.status}, "
            f"closed at {closed_at_text}"
        )
        if part_no is not None:
            print(f"Stock after: {part_no} = {spare_stock[part_no]}")
            print(
                f"Parts cost charged to {work_order.wo_id}: "
                f"{work_order.parts_cost:.2f}"
            )

        section("T-05 - Mean time to repair (F-07)")
        history_closed_at = request.created_at - timedelta(days=10)
        history_work_order = WorkOrder(
            wo_id="WO-DEMO-000",
            request_id=f"{request.request_id}-HIST",
            asset_id=asset.asset_id,
            status="closed",
            skill_required=skill_required,
            technician_id=dispatched.tech_id,
            lock_out_confirmed=True,
            lock_number="LOCK-DEMO-000",
            due_by=history_closed_at,
            closed_at=history_closed_at,
        )
        history_record = RepairRecord(
            wo_id=history_work_order.wo_id,
            cause_code=repair_record.cause_code,
            action_taken="Temporary seal repair",
            downtime_min=60,
            root_cause_text="Seal wear",
            closed_by=dispatched.tech_id,
        )
        closed_times = [
            item.closed_at
            for item in (history_work_order, work_order)
            if item.closed_at is not None
        ]
        period_start = min(closed_times) - timedelta(days=30)
        period_end = max(closed_times) + timedelta(days=1)
        mttr = self.reports.mttr(
            [history_work_order, work_order],
            [history_record, repair_record],
            [asset],
            period_start,
            period_end,
        )
        print(f"MTTR for {asset.asset_id}: {mttr:.1f} minutes")

        section("T-06 - Repeat failures (F-07)")
        repeats = self.reports.repeat_failures(
            [history_work_order, work_order],
            [history_record, repair_record],
        )
        print(f"Repeat failures detected: {len(repeats)}")
        for repeat in repeats:
            print(f"  {repeat.wo_id} on cause {repeat.cause_code}")

        section("T-07 - SLA monitoring (F-08)")
        sla_created_at = request.created_at
        sla_request = self.intake.create_request(
            asset_id=asset.asset_id,
            reported_by="Operator 2",
            symptom="Pump overheating",
            safety_impact="major",
            production_impact="none",
            criticality=asset.criticality,
            request_id="REQ-DEMO-SLA",
            created_at=sla_created_at,
        )
        sla_work_order = WorkOrder(
            wo_id="WO-DEMO-SLA",
            request_id=sla_request.request_id,
            asset_id=asset.asset_id,
            status="new",
            skill_required=skill_required,
            technician_id=None,
            lock_out_confirmed=False,
            lock_number=None,
            due_by=self.intake.calculate_due_by(
                sla_request.priority,
                sla_created_at,
            ),
        )
        for elapsed_minutes in (30, 120):
            notifications = self.sla.monitor(
                [sla_work_order],
                [sla_request],
                now=sla_created_at + timedelta(minutes=elapsed_minutes),
            )
            print(f"After {elapsed_minutes} minutes:")
            for notification in notifications:
                print(
                    f"  level {notification['level']} "
                    f"{notification['priority']}: "
                    f"{notification['message']}"
                )
            if not notifications:
                print("  no notification")

        print()
        print("Demo complete.")
        print("Demo data was not saved.")


def main(argv=None):
    app = MaintenanceCLI()
    return app.run()


if __name__ == "__main__":
    raise SystemExit(main())
