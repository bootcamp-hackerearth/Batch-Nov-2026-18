# Sprint 1 Retro:
# START: Write pytest.raises tests before writing custom exceptions.
# STOP: Leaving mypy checks until the end of the day.
# CONTINUE: Keeping validation in gradebook/ and keeping cli.py thin.
# Sprint 2 Action: Run mypy and pytest before every commit.

import argparse
import logging
import sys
from gradebook import (
    STATE_FILE,
    GradebookError,
    add_record,
    fetch,
    list_records,
    load,
    load_file,
    load_or_empty,
    save,
    summarise,
)
def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog='gradebook')
    sub = parser.add_subparsers(dest='command', required=True)

    p_load = sub.add_parser('load', help='Load records from a file')
    p_load.add_argument('path')

    p_add = sub.add_parser('add', help='Add one record')
    p_add.add_argument('name')
    p_add.add_argument('score', type=int)

    p_list = sub.add_parser('list', help='List records')
    p_list.add_argument('--passing', action='store_true')

    sub.add_parser('report', help='Summary statistics')

    p_fetch = sub.add_parser('fetch', help='Fetch a supplementary record')
    p_fetch.add_argument('id', type=int)

    p_save = sub.add_parser('save', help='Save state to JSON')
    p_save.add_argument('path', nargs='?', default=str(STATE_FILE))

    p_load_state = sub.add_parser('load-state', help='Load state from JSON')
    p_load_state.add_argument('path', nargs='?', default=str(STATE_FILE))
    return parser
def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
    args = build_parser().parse_args(argv)
    try:
        if args.command == 'load':
            records = load_file(args.path)
            save(records)
            print(f'loaded {len(records)} records')
        elif args.command == 'add':
            rec = add_record(args.name, args.score)
            print(f'added {rec}')
        elif args.command == 'list':
            for rec in list_records(load_or_empty(), passing_only=args.passing):
                print(rec)
        elif args.command == 'report':
            print(summarise(load_or_empty()))
        elif args.command == 'fetch':
            data = fetch(args.id)
            if data is None:
                print('error: could not fetch record', file=sys.stderr)
                return 1
            print(data)
        elif args.command == 'save':
            print(f'saved to {save(load_or_empty(), args.path)}')
        elif args.command == 'load-state':
            records = load(args.path)
            save(records)
            print(f'restored {len(records)} records')
        return 0
    except GradebookError as e:
        print(f'error: {e}', file=sys.stderr)
        return 1
if __name__ == '__main__':
    sys.exit(main())
