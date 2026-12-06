import importlib

import pytest

import config


SETTINGS = {
    "P1_RESPONSE_MIN": 30,
    "P2_RESPONSE_HOURS": 2,
    "P3_RESPONSE_HOURS": 8,
    "P4_RESPONSE_WORKDAYS": 3,
    "REPEAT_WINDOW_DAYS": 30,
}


def clear_settings(monkeypatch):
    for name in SETTINGS:
        monkeypatch.delenv(name, raising=False)


def test_default_values(monkeypatch):
    clear_settings(monkeypatch)

    reloaded = importlib.reload(config)

    for name, expected in SETTINGS.items():
        assert getattr(reloaded, name) == expected

    assert not hasattr(reloaded, "DATABASE_URL")


def test_environment_overrides(monkeypatch):
    clear_settings(monkeypatch)
    monkeypatch.setenv("P1_RESPONSE_MIN", "45")
    monkeypatch.setenv("REPEAT_WINDOW_DAYS", "60")

    reloaded = importlib.reload(config)

    assert reloaded.P1_RESPONSE_MIN == 45
    assert reloaded.REPEAT_WINDOW_DAYS == 60


@pytest.mark.parametrize("name", SETTINGS)
def test_invalid_integer_raises(monkeypatch, name):
    clear_settings(monkeypatch)
    monkeypatch.setenv(name, "not-a-number")

    with pytest.raises(ValueError):
        importlib.reload(config)

    monkeypatch.delenv(name, raising=False)
    importlib.reload(config)
