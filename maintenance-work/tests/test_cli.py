from unittest.mock import patch

import pytest

import cli
from exceptions import NoTechnicianError
from models import Asset, Technician


def test_cli_main_runs_end_to_end(capsys) -> None:
    exit_code = cli.main()
    captured = capsys.readouterr()

    assert exit_code == 0
    for marker in (
        "Seeded data",
        "T-01 - Intake and priority",
        "T-02 - Technician dispatch",
        "T-03 - Lock-out safety",
        "T-08 - Parts consumption",
        "T-04 - Repair closure",
        "T-05 - Mean time to repair",
        "T-06 - Repeat failures",
        "T-07 - SLA monitoring",
        "Demo complete.",
    ):
        assert marker in captured.out


def test_cli_main_generates_random_samples_when_unseeded(capsys) -> None:
    samples = set()
    for _ in range(5):
        assert cli.main([]) == 0
        out = capsys.readouterr().out
        demo_lines = tuple(
            line
            for line in out.splitlines()
            if line.startswith(("Demo asset:", "Seed technician:", "Parts used:"))
        )
        samples.add(demo_lines)

    assert len(samples) > 1


def test_cli_main_reproduces_sample_with_seed_flag(capsys) -> None:
    assert cli.main(["--seed", "42"]) == 0
    first = [
        line
        for line in capsys.readouterr().out.splitlines()
        if line.startswith(("Demo asset:", "Seed technician:", "Parts used:"))
    ]

    assert cli.main(["--seed", "42"]) == 0
    second = [
        line
        for line in capsys.readouterr().out.splitlines()
        if line.startswith(("Demo asset:", "Seed technician:", "Parts used:"))
    ]

    assert first == second


def test_cli_main_returns_nonzero_when_dispatch_fails(capsys) -> None:
    with patch(
        "cli.WorkOrderService.dispatch",
        side_effect=NoTechnicianError("no technician available"),
    ):
        exit_code = cli.main()

    captured = capsys.readouterr()
    assert exit_code == 1
    assert "Dispatch failed: no technician available" in captured.out


def test_find_demo_setup_raises_when_no_usable_pair() -> None:
    assets = [Asset("A-1", "Zone 1", "A", ["electrical"], ["CAUSE-01"])]
    technicians = [Technician("T-1", ["electrical"], "Zone 2", "A", False)]

    with pytest.raises(RuntimeError):
        cli.find_demo_setup(assets, technicians)
