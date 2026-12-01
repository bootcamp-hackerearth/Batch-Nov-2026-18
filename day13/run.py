# Form 1 (from-import): best when pulling a few specific names from a module or package.
from gradebook import parse_line, grade, passing

# Form 2 (import module): best when using many items from a module or avoiding name clashes.
import gradebook.grading

# Form 3 (as-alias): best for shortening long dotted names or avoiding a clash in the current file.
import gradebook.parsing as gp


def main() -> None:
    raw_lines = ['alice:92', 'bob:55']
    records = [parse_line(line) for line in raw_lines]

    summary = ' | '.join(f'{name}: {score} ({grade(score)})' for name, score in records)
    print(summary)

    # Using the other two import forms
    passed = gradebook.grading.passing(records)
    print('Passing:', passed)
    print('Demo:', gp.parse_line('demo:75'))


# Shadowing trap (do NOT create a json.py file):
# If a file named json.py sits next to run.py, Python finds it before the standard
# library because sys.path[0] is always the script's own folder. Any `import json`
# (even inside libraries like requests) will load that local file instead of the
# real json module and fail with AttributeError on json.loads / json.dumps.


if __name__ == '__main__':
    main()


# Reflection:
# Why must __init__.py stay light?
# __init__.py runs the first time anything from the package is imported. If it does
# slow work like reading files, calling APIs, or printing output, every script or test
# that imports even one small function from the package gets slowed down and hits those
# side effects. Keeping it to simple re-exports keeps imports fast and clean.
