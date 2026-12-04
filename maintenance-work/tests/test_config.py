import importlib

import pytest
import config


def test_config_default_values(monkeypatch):

    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("P1_RESPONSE_MIN", raising=False)
    monkeypatch.delenv("P2_RESPONSE_HOURS", raising=False)
    monkeypatch.delenv("P3_RESPONSE_HOURS", raising=False)
    monkeypatch.delenv("P4_RESPONSE_WORKDAYS", raising=False)
    monkeypatch.delenv("REPEAT_WINDOW_DAYS", raising=False)

    importlib.reload(config)

    assert config.DATABASE_URL == "postgresql://localhost/maintenance"
    assert config.P1_RESPONSE_MIN == 30
    assert config.P2_RESPONSE_HOURS == 2
    assert config.P3_RESPONSE_HOURS == 8
    assert config.P4_RESPONSE_WORKDAYS == 3
    assert config.REPEAT_WINDOW_DAYS == 30


def test_config_environment_override(monkeypatch):

    monkeypatch.setenv("P1_RESPONSE_MIN", "45")

    importlib.reload(config)

    assert config.P1_RESPONSE_MIN == 45


def test_config_invalid_integer(monkeypatch):

    monkeypatch.setenv("P1_RESPONSE_MIN", "invalid")

    with pytest.raises(ValueError):
        importlib.reload(config)

    # Reload again after removing the invalid value
    monkeypatch.delenv("P1_RESPONSE_MIN")
    importlib.reload(config)