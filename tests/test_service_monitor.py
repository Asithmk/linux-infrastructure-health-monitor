"""Tests for process and service monitoring."""

from unittest.mock import patch

import psutil

from src.service_monitor import check_process_running


@patch("src.service_monitor.psutil.process_iter")
def test_process_is_running(mock_process_iter):
    """A matching process should be detected."""
    mock_process = type(
        "MockProcess",
        (),
        {"info": {"pid": 1234, "name": "nginx"}},
    )()

    mock_process_iter.return_value = [mock_process]

    result = check_process_running("nginx")

    assert result["process_name"] == "nginx"
    assert result["running"] is True
    assert result["process_ids"] == [1234]


@patch("src.service_monitor.psutil.process_iter")
def test_process_is_not_running(mock_process_iter):
    """An absent process should return running=False."""
    mock_process_iter.return_value = []

    result = check_process_running("nginx")

    assert result["running"] is False
    assert result["process_ids"] == []


@patch("src.service_monitor.psutil.process_iter")
def test_process_name_is_case_insensitive(mock_process_iter):
    """Process-name matching should ignore letter case."""
    mock_process = type(
        "MockProcess",
        (),
        {"info": {"pid": 5678, "name": "Nginx"}},
    )()

    mock_process_iter.return_value = [mock_process]

    result = check_process_running("nginx")

    assert result["running"] is True
    assert result["process_ids"] == [5678]


@patch("src.service_monitor.psutil.process_iter")
def test_process_access_denied_is_handled(mock_process_iter):
    """Processes that cannot be inspected should be skipped."""
    mock_process = type(
        "MockProcess",
        (),
        {"info": {"pid": 9999, "name": "nginx"}},
    )()

    mock_process_iter.return_value = [
        type(
            "RestrictedProcess",
            (),
            {
                "info": property(
                    lambda self: (_ for _ in ()).throw(
                        psutil.AccessDenied(pid=9998)
                    )
                )
            },
        )(),
        mock_process,
    ]

    result = check_process_running("nginx")

    assert result["running"] is True
    assert result["process_ids"] == [9999]


@patch("src.service_monitor.psutil.process_iter")
def test_process_disappears_during_inspection(mock_process_iter):
    """A process that disappears should be safely skipped."""

    disappearing_process = type(
        "DisappearingProcess",
        (),
        {
            "info": property(
                lambda self: (_ for _ in ()).throw(
                    psutil.NoSuchProcess(pid=1234)
                )
            )
        },
    )()

    mock_process_iter.return_value = [disappearing_process]

    result = check_process_running("nginx")

    assert result["running"] is False
    assert result["process_ids"] == []
