import argparse
import sys

from gradebook import (
    GradebookError,
    add_record,
    fetch,
    list_records,
    load_file,
    report,
    save,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="gradebook")
    sub = parser.add_subparsers(dest="command", required=True)

    p_load = sub.add_parser("load", help="Load records from a file")
    p_load.add_argument("path")

    p_add = sub.add_parser("add", help="Add one record")
    p_add.add_argument("name")
    p_add.add_argument("score", type=int)

    p_list = sub.add_parser("list", help="List records")
    p_list.add_argument("--passing", action="store_true")

    sub.add_parser("report", help="Summary statistics")

    p_save = sub.add_parser("save", help="Save records to a file")
    p_save.add_argument("path")

    p_fetch = sub.add_parser("fetch", help="Fetch a supplementary record")
    p_fetch.add_argument("id", type=int)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    try:
        if args.command == "load":
            records = load_file(args.path)
            print(f"loaded {len(records)} records")
        elif args.command == "add":
            add_record(args.name, args.score)
        elif args.command == "list":
            for record in list_records(passing_only=args.passing):
                print(f"{record.name}: {record.score} ({record.grade})")
        elif args.command == "report":
            print(report())
        elif args.command == "save":
            records = list_records()
            save(records, args.path)
            print(f"saved {len(records)} records to {args.path}")
        elif args.command == "fetch":
            print(fetch(args.id))
    except GradebookError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
