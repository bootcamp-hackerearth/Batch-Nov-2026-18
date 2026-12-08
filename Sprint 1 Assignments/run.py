import json
import sys

# 1. import module: best when explicit module qualification improves clarity and avoids name clashes.
import gradebook.grading

# 2. from-import: best when importing a few distinct, frequently used symbols so calls stay concise.
from gradebook.parsing import parse_line

# 3. as-alias: best when shortening a long module path or resolving a naming collision.
import gradebook.parsing as gp


def main():
    raw_lines = ["Alice:92", "Bob:55"]
    records = [parse_line(line) for line in raw_lines]

    summary = " | ".join(
        f"{record.name}: {record.score} ({gradebook.grading.grade(record.score)}, "
        f"{'PASS' if record.score >= gp.PASS_MARK else 'FAIL'})"
        for record in records
    )
    print(summary)

    '''Safe shadowing-trap demonstration (without creating a broken json.py):
    If a file named 'json.py' sat next to 'run.py', 'import json' above would load
    that local file instead of Python's standard-library 'json' module.
    Why? Python searches 'sys.path' from index 0 onward, and 'sys.path[0]' is
    always the directory containing the executed script ('run.py'), which comes
    BEFORE the standard library directory. Calling 'json.loads()' or 'json.dumps()'
    would then fail with AttributeError (or trigger a circular import error),
    breaking both this script and any library code that imports 'json'./'''

    print(f"sys.path[0] = {sys.path[0]!r}")
    print(f"json loaded from: {json.__file__} (test dumps: {json.dumps({'ok': True})})")


if __name__ == "__main__":
    main()
