
import argparse
from pathlib import Path
from typing import Any

from gradebook.errors import GradebookError
from gradebook.models import TraineeRecord
from gradebook.parsing import load_file
from gradebook.reports import list_records, summarise
from gradebook.storage import save_records, load_records
from gradebook.services import fetch


STATE_FILE = Path("gradebook.json")


def get_saved_records() -> list[TraineeRecord]:
    """Return saved records, or an empty list if no state exists."""
    if STATE_FILE.exists():
        return load_records(STATE_FILE)

    return []


def command_load(args: argparse.Namespace) -> None:
    records = load_file(args.file)

    # Count non-empty input lines to calculate skipped rows.
    lines = Path(args.file).read_text(encoding="utf-8").splitlines()
    total_rows = sum(1 for line in lines if line.strip())
    skipped = total_rows - len(records)

    save_records(records, STATE_FILE)

    print(f"Successfully loaded {len(records)} records.")
    print(f"Skipped rows: {skipped}")


def command_add(args: argparse.Namespace) -> None:
    records = get_saved_records()

    new_record = TraineeRecord(
        name=args.name,
        score=args.score
    )

    records.append(new_record)
    save_records(records, STATE_FILE)

    print(f"Added {new_record.name} successfully!")
    print(f"Grade: {new_record.grade}")


def command_list(args: argparse.Namespace) -> None:
    records = get_saved_records()

    if not records:
        print("No records available. Use the load command first.")
        return

    sorted_records = list_records(
        records,
        passing_only=args.passing
    )

    if not sorted_records:
        print("No passing records found.")
        return

    print("\nTRAINEE RECORDS")
    print("-" * 40)

    for record in sorted_records:
        print(
            f"{record.name:<15} "
            f"Score: {record.score:<3} "
            f"Grade: {record.grade}"
        )


def command_report(args: argparse.Namespace) -> None:
    records = get_saved_records()

    if not records:
        print("No records available. Use the load command first.")
        return

    summary = summarise(records)

    print("\nGRADEBOOK REPORT")
    print("-" * 40)

    print("Total trainees:", summary["count"])
    print("Average score:", round(summary["mean"], 2))
    print("Minimum score:", summary["min"])
    print("Maximum score:", summary["max"])
    print("Grade distribution:", summary["grades"])


def command_fetch(args: argparse.Namespace) -> None:
    print(f"Fetching trainee ID {args.trainee_id}...")

    data = fetch(args.trainee_id)

    if data is None:
        print("Could not fetch trainee information.")
        return

    address = data.get("address", {})
    city = address.get("city", "Unknown") if isinstance(address, dict) else "Unknown"

    print("API request successful!")
    print("Name:", data.get("name", "Unknown"))
    print("Email:", data.get("email", "Unknown"))
    print("City:", city)


def command_save(args: argparse.Namespace) -> None:
    records = get_saved_records()

    if not records:
        print("No records available to save.")
        return

    save_records(records, args.file)
    print(f"Saved {len(records)} records to {args.file}")


def command_load_state(args: argparse.Namespace) -> None:
    if not Path(args.file).exists():
        print(f"State file not found: {args.file}")
        return

    records = load_records(args.file)
    save_records(records, STATE_FILE)

    print(f"Restored {len(records)} records successfully.")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="CLI Gradebook Application"
    )

    subparsers = parser.add_subparsers(
        dest="command",
        required=True
    )

    # LOAD command
    load_parser = subparsers.add_parser(
        "load",
        help="Load records from a text file"
    )
    load_parser.add_argument("file")
    load_parser.set_defaults(func=command_load)

    # ADD command
    add_parser = subparsers.add_parser(
        "add",
        help="Add a trainee"
    )
    add_parser.add_argument("name")
    add_parser.add_argument("score", type=int)
    add_parser.set_defaults(func=command_add)

    # LIST command
    list_parser = subparsers.add_parser(
        "list",
        help="List trainee records"
    )
    list_parser.add_argument(
        "--passing",
        action="store_true",
        help="Show only passing trainees"
    )
    list_parser.set_defaults(func=command_list)

    # REPORT command
    report_parser = subparsers.add_parser(
        "report",
        help="Display gradebook statistics"
    )
    report_parser.set_defaults(func=command_report)

    # FETCH command
    fetch_parser = subparsers.add_parser(
        "fetch",
        help="Fetch trainee information from an API"
    )
    fetch_parser.add_argument("trainee_id", type=int)
    fetch_parser.set_defaults(func=command_fetch)

    # SAVE command
    save_parser = subparsers.add_parser(
        "save",
        help="Save records to a JSON file"
    )
    save_parser.add_argument(
        "file",
        nargs="?",
        default=str(STATE_FILE)
    )
    save_parser.set_defaults(func=command_save)

    # LOAD-STATE command
    state_parser = subparsers.add_parser(
        "load-state",
        help="Restore records from a JSON file"
    )
    state_parser.add_argument(
        "file",
        nargs="?",
        default=str(STATE_FILE)
    )
    state_parser.set_defaults(func=command_load_state)

    args = parser.parse_args()

    try:
        args.func(args)
        return 0

    except GradebookError as error:
        print(f"Error: {error}")
        return 1

    except (OSError, ValueError) as error:
        print(f"File or data error: {error}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
