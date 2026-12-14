import runpy
import warnings


def run_module(name: str) -> None:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        runpy.run_module(name, run_name="__main__")


def test_package_main_entrypoint(capsys):
    run_module("gradebook")

    assert "Alice: 92 (A, PASS)" in capsys.readouterr().out


def test_grading_module_entrypoint(capsys):
    run_module("gradebook.grading")

    assert "grade(75) gives grade as B" in capsys.readouterr().out


def test_reports_module_entrypoint(capsys):
    run_module("gradebook.reports")

    assert "'count': 5" in capsys.readouterr().out
