"""Tests for the command-line interface."""

from unittest.mock import patch

from src.cli import main


@patch("src.cli.run_monitoring_from_config")
def test_cli_runs_successfully(mock_monitor, monkeypatch, capsys):
    """The CLI should execute monitoring and display its result."""

    mock_monitor.return_value = {
        "report": {
            "overall_status": "HEALTHY",
            "system": {"hostname": "test-host"},
        },
        "report_path": "reports/test.json",
    }

    monkeypatch.setattr("sys.argv", ["src"])

    exit_code = main()

    output = capsys.readouterr().out

    assert exit_code == 0
    assert "Overall status: HEALTHY" in output
    assert "Hostname: test-host" in output
    assert "reports/test.json" in output


@patch("src.cli.run_monitoring_from_config")
def test_cli_accepts_custom_arguments(mock_monitor, monkeypatch):
    """The CLI should accept custom config and output paths."""

    mock_monitor.return_value = {
        "report": {
            "overall_status": "HEALTHY",
            "system": {"hostname": "test-host"},
        },
        "report_path": "custom/report.json",
    }

    monkeypatch.setattr(
        "sys.argv",
        [
            "src",
            "--config",
            "custom/config.yaml",
            "--output-dir",
            "custom",
        ],
    )

    exit_code = main()

    assert exit_code == 0
    mock_monitor.assert_called_once_with(
        config_path="custom/config.yaml",
        output_dir="custom",
    )


@patch("src.cli.run_monitoring_from_config")
def test_cli_handles_monitoring_failure(mock_monitor, monkeypatch, capsys):
    """The CLI should return an error code if monitoring fails."""

    mock_monitor.side_effect = ValueError("Invalid configuration")

    monkeypatch.setattr("sys.argv", ["src"])

    exit_code = main()

    output = capsys.readouterr().out

    assert exit_code == 1
    assert "Monitoring failed: Invalid configuration" in output


def test_module_entry_point_invokes_cli():
    """The module entry point should invoke the CLI and exit."""
    import runpy

    import pytest

    with patch("src.cli.main", return_value=0) as mock_main:
        with pytest.raises(SystemExit) as exit_info:
            runpy.run_module("src", run_name="__main__")

    assert exit_info.value.code == 0
    mock_main.assert_called_once_with()
