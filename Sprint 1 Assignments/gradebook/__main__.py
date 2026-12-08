# Executing 'python -m gradebook' runs this file after 'gradebook/__init__.py'.

from .grading import grade
from .parsing import PASS_MARK, parse_line


def main() -> None:
    records = [parse_line(line) for line in ["Alice:92", "Bob:55"]]
    summary = " | ".join(
        f"{r.name}: {r.score} ({grade(r.score)}, "
        f"{'PASS' if r.score >= PASS_MARK else 'FAIL'})"
        for r in records
    )
    print(summary)


if __name__ == "__main__":
    main()
