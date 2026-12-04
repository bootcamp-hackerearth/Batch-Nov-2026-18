import logging

import pytest

from decorators import logged, timed


@logged
def add(first, second):
    return first + second


@logged
@timed
def sample():
    return "ok"


@timed
def fail():
    raise RuntimeError("boom")


def test_logged_returns_function_result():
    assert add(2, 3) == 5


def test_decorators_preserve_function_metadata():
    assert add.__name__ == "add"
    assert sample.__name__ == "sample"
    assert fail.__name__ == "fail"


def test_logged_logs_call_and_return(caplog):
    with caplog.at_level(logging.INFO, logger="decorators"):
        add(2, 3)

    messages = [record.message for record in caplog.records]

    assert "calling add" in messages
    assert "add returned" in messages


def test_timed_logs_duration(caplog):
    with caplog.at_level(logging.DEBUG, logger="decorators"):
        sample()

    assert any(
        "sample took" in record.message
        for record in caplog.records
    )


def test_timed_logs_duration_when_function_raises(caplog):
    with caplog.at_level(logging.DEBUG, logger="decorators"):
        with pytest.raises(RuntimeError):
            fail()

    assert any(
        "fail took" in record.message
        for record in caplog.records
    )
