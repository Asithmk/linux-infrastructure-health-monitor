"""Tests for controlled service recovery."""

import subprocess
from unittest.mock import patch

import pytest

from src.recovery import run_recovery_command


@patch("src.recovery.subprocess.run")
def test_recovery_command_success(mock_run):
    """A command with exit code zero should succeed."""
    mock_run.return_value = subprocess.CompletedProcess(
        args=["echo", "healthy"],
        returncode=0,
        stdout="healthy\n",
        stderr="",
    )

    result = run_recovery_command(["echo", "healthy"])

    assert result["success"] is True
    assert result["return_code"] == 0
    assert result["stdout"] == "healthy"
    assert result["error"] is None

    mock_run.assert_called_once_with(
        ["echo", "healthy"],
        capture_output=True,
        text=True,
        timeout=10.0,
        check=False,
        shell=False,
    )


@patch("src.recovery.subprocess.run")
def test_recovery_command_failure(mock_run):
    """A non-zero exit code should indicate failure."""
    mock_run.return_value = subprocess.CompletedProcess(
        args=["false"],
        returncode=1,
        stdout="",
        stderr="Command failed\n",
    )

    result = run_recovery_command(["false"])

    assert result["success"] is False
    assert result["return_code"] == 1
    assert result["stderr"] == "Command failed"


@patch("src.recovery.subprocess.run")
def test_recovery_command_timeout(mock_run):
    """A command exceeding its timeout should be handled."""
    mock_run.side_effect = subprocess.TimeoutExpired(
        cmd=["sleep", "20"],
        timeout=2.0,
    )

    result = run_recovery_command(
        ["sleep", "20"],
        timeout=2.0,
    )

    assert result["success"] is False
    assert result["return_code"] is None
    assert result["error"] == "Command timed out after 2.0 seconds."


@patch("src.recovery.subprocess.run")
def test_recovery_command_os_error(mock_run):
    """Operating-system errors should be returned safely."""
    mock_run.side_effect = FileNotFoundError("Command not found")

    result = run_recovery_command(["missing-command"])

    assert result["success"] is False
    assert result["return_code"] is None
    assert result["error"] == "Command not found"


def test_recovery_rejects_empty_command():
    """An empty command should raise ValueError."""
    with pytest.raises(ValueError):
        run_recovery_command([])


def test_recovery_rejects_invalid_command_arguments():
    """Command arguments must be non-empty strings."""
    with pytest.raises(ValueError):
        run_recovery_command(["echo", ""])


def test_recovery_rejects_invalid_timeout():
    """Timeout must be greater than zero."""
    with pytest.raises(ValueError):
        run_recovery_command(["echo", "test"], timeout=0)
