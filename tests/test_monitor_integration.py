"""Integration tests for monitoring and JSON reporting."""

import json

import pytest
from unittest.mock import patch

from src.monitor import run_monitoring


@patch("src.monitor.collect_system_metrics")
def test_run_monitoring_saves_health_report(
    mock_system,
    tmp_path,
):
    """Monitoring should collect metrics and save a JSON report."""

    mock_system.return_value = {
        "hostname": "test-host",
        "cpu_percent": 20.0,
        "memory": {"percent": 30.0},
        "disk": {"percent": 40.0},
    }

    result = run_monitoring(output_dir=str(tmp_path))

    report_path = result["report_path"]

    assert result["report"]["overall_status"] == "HEALTHY"
    assert result["report"]["system"]["hostname"] == "test-host"

    with open(report_path, encoding="utf-8") as report_file:
        saved_report = json.load(report_file)

    assert saved_report == result["report"]


@patch("src.monitor.collect_system_metrics")
def test_run_monitoring_creates_output_directory(
    mock_system,
    tmp_path,
):
    """Monitoring should create a missing reports directory."""

    mock_system.return_value = {
        "hostname": "test-host",
        "cpu_percent": 20.0,
        "memory": {"percent": 30.0},
        "disk": {"percent": 40.0},
    }

    output_dir = tmp_path / "monitoring_reports"

    result = run_monitoring(output_dir=str(output_dir))

    assert output_dir.exists()
    assert output_dir.is_dir()
    assert result["report_path"].endswith(".json")


@patch("src.monitor.collect_system_metrics")
def test_run_monitoring_propagates_system_collection_failure(
    mock_system,
    tmp_path,
):
    """Monitoring should propagate system collection failures."""
    mock_system.side_effect = OSError("System metrics unavailable")

    with pytest.raises(OSError, match="System metrics unavailable"):
        run_monitoring(output_dir=str(tmp_path))

    assert list(tmp_path.glob("*.json")) == []
