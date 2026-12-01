# Running `python -m gradebook` executes this file (gradebook/__main__.py)
# right after Python loads gradebook/__init__.py.
from gradebook import parse_line, grade, passing


def main() -> None:
    lines = ['alice:92', 'bob:55', 'charlie:78']
    records = [parse_line(line) for line in lines]

    output = ' | '.join(f'{name}: {score} ({grade(score)})' for name, score in records)
    print(output)
    print('Passing:', passing(records))


if __name__ == '__main__':
    main()
